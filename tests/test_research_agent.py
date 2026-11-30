"""Tests for Agent 1: Research Agent, search tools, exclusion filter, and budget guard."""

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
import pytest

from src.agents.research_agent import ResearchAgent
from src.models.brief import WeeklyBrief
from src.models.idea import RawResult
from src.tools.arxiv_search import ArxivSearchTool
from src.tools.deduplication import ExclusionFilter, SemanticDeduplicator
from src.tools.scoring import ViralityScorer
from src.tools.tavily_search import TavilyBudgetExceededError, TavilySearchTool


@pytest.mark.unit
def test_tavily_returns_results(tmp_path, mock_tavily_response):
    """TC-01: Tavily search tool returns normalized RawResult items and tracks usage."""
    tool = TavilySearchTool(api_key="test_key", state_dir=tmp_path)
    tool.client = MagicMock()
    tool.client.search.return_value = mock_tavily_response

    results = tool.search("AI breakthroughs this week", use_cache=False)

    assert len(results) >= 1
    assert isinstance(results[0], RawResult)
    assert results[0].title
    assert results[0].url.startswith("https://")
    assert tool.get_monthly_calls() == 1


@pytest.mark.unit
def test_arxiv_returns_recent_papers():
    """TC-02: ArXiv search returns papers published within the last 7 days."""
    tool = ArxivSearchTool()
    recent_paper = SimpleNamespace(
        title="Reasoning in Multi-Agent Systems",
        summary="We study autonomous multi-agent reasoning.",
        entry_id="https://arxiv.org/abs/2611.99999",
        published=datetime.now(tz=timezone.utc) - timedelta(days=2),
    )
    old_paper = SimpleNamespace(
        title="Old Paper From Last Month",
        summary="Outdated paper.",
        entry_id="https://arxiv.org/abs/2610.00001",
        published=datetime.now(tz=timezone.utc) - timedelta(days=30),
    )
    tool.client = MagicMock()
    tool.client.results.return_value = [recent_paper, old_paper]

    results = tool.search(days_lookback=7)

    assert len(results) == 1
    assert results[0].source_name == "ArXiv"
    assert results[0].title == "Reasoning in Multi-Agent Systems"


@pytest.mark.unit
def test_funding_announcements_excluded(mock_tavily_response):
    """TC-03: Exclusion filter removes funding/acquisition/noise stories."""
    filt = ExclusionFilter()
    raw = [
        RawResult(
            title=item["title"],
            summary=item["content"],
            source_name="Tavily",
            url=item["url"],
        )
        for item in mock_tavily_response["results"]
    ]
    kept = filt.filter_results(raw)

    titles = [r.title for r in kept]
    assert "OpenAI Raises $5 Billion Series D at $300B Valuation" not in titles
    assert len(kept) == len(raw) - 1


@pytest.mark.unit
def test_tavily_budget_guard(tmp_path):
    """TC-11: Budget tracker blocks calls once monthly limit (480) is reached."""
    tool = TavilySearchTool(api_key="test_key", state_dir=tmp_path)
    month_key = tool._get_current_month_key()
    tool._save_usage({month_key: 480})

    with pytest.raises(TavilyBudgetExceededError):
        tool.search("should be blocked", use_cache=False)


@pytest.mark.asyncio
@pytest.mark.integration
async def test_research_agent_produces_valid_brief(tmp_path, mock_tavily_response):
    """TC-06: ResearchAgent end-to-end produces a valid WeeklyBrief with up to 5 ideas."""
    tavily_tool = TavilySearchTool(api_key="test_key", state_dir=tmp_path)
    tavily_tool.client = MagicMock()
    tavily_tool.client.search.return_value = mock_tavily_response

    arxiv_tool = ArxivSearchTool()
    arxiv_tool.client = MagicMock()
    arxiv_tool.client.results.return_value = []

    dedup = SemanticDeduplicator(api_key="test_key")
    dedup._compute_embeddings = MagicMock(return_value=np.eye(5, dtype=np.float32))

    scorer = ViralityScorer(api_key="test_key")
    scorer._call_gemini_batch = MagicMock(
        return_value=[
            {
                "index": i,
                "novelty": 9 - i * 0.5,
                "practical_impact": 9 - i * 0.3,
                "visual_potential": 8.0,
                "discussion_factor": 8.0,
                "timeliness": 9.0,
                "summary": f"Summary for story {i}",
                "why_viral": f"Viral reason for story {i}",
                "category": "LLM",
            }
            for i in range(5)
        ]
    )

    agent = ResearchAgent(
        tavily_tool=tavily_tool,
        arxiv_tool=arxiv_tool,
        deduplicator=dedup,
        scorer=scorer,
    )
    agent.state_root = tmp_path

    brief = await agent.run()
    assert isinstance(brief, WeeklyBrief)
    assert len(brief.ideas) == 5
    assert brief.ideas[0].rank == 1
    assert (agent.week_folder / "brief.json").exists()
    assert (agent.week_folder / "brief.md").exists()
