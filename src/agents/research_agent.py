"""
Agent 1: Research Agent
LangGraph pipeline: search -> filter -> deduplicate -> score -> generate_brief
Produces brief.json (WeeklyBrief) and brief.md in state/weeks/WeekXX_YYYY/.
"""

from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from src.agents.base_agent import BaseAgent
from src.models.brief import WeeklyBrief
from src.models.idea import RawResult, ScoredIdea
from src.tools.arxiv_search import ArxivSearchTool
from src.tools.deduplication import ExclusionFilter, MergedResult, SemanticDeduplicator
from src.tools.scoring import ViralityScorer
from src.tools.tavily_search import TavilySearchTool
from src.utils.date_utils import get_current_week, get_last_7_days


class ResearchState(TypedDict, total=False):
    raw_results: list[RawResult]
    tavily_calls_used: int
    filtered_results: list[RawResult]
    merged_results: list[MergedResult]
    scored_ideas: list[ScoredIdea]
    brief: WeeklyBrief
    brief_markdown: str
    error: str | None


def format_brief_markdown(brief: WeeklyBrief) -> str:
    """Render a WeeklyBrief into a clean newsletter-style Markdown document."""
    lines = [
        f"# Weekly AI & Data Science Content Brief — Week {brief.week_number:02d}, {brief.year}",
        "",
        f"> **Generated:** {brief.generated_at.strftime('%Y-%m-%d %H:%M UTC')}  ",
        f"> **Window:** {brief.date_range_start.strftime('%Y-%m-%d')} to {brief.date_range_end.strftime('%Y-%m-%d')}  ",
        f"> **Searched:** {brief.total_results_searched} results → **Filtered:** {brief.total_after_filtering} unique stories  ",
        f"> **Tavily API calls used:** {brief.tavily_calls_used}",
        "",
        "---",
        "",
        "## Top 5 Content Ideas (Ranked by Virality Score)",
        "",
    ]

    for idea in brief.ideas:
        platforms = ", ".join(idea.platforms_found_on) if idea.platforms_found_on else "Web"
        lines.extend(
            [
                f"### {idea.rank}. {idea.title}",
                "",
                f"**Score:** `{idea.virality_score}/100` ({idea.score_label}) | **Category:** `{idea.category}` | **Found on:** {platforms}",
                "",
                f"**Summary:** {idea.summary}",
                "",
                f"**Why It Will Go Viral (LinkedIn & Instagram):** {idea.why_viral}",
                "",
                "**Score Breakdown:** "
                f"Novelty `{idea.novelty}/10` · Impact `{idea.practical_impact}/10` · "
                f"Visual `{idea.visual_potential}/10` · Discussion `{idea.discussion_factor}/10` · "
                f"Timeliness `{idea.timeliness}/10`",
                "",
                f"**Primary Source:** [{idea.primary_url}]({idea.primary_url})",
            ]
        )
        if idea.additional_urls:
            extra = " · ".join(f"[Link {i+1}]({u})" for i, u in enumerate(idea.additional_urls))
            lines.append(f"**Additional Sources:** {extra}")
        lines.extend(["", "---", ""])

    return "\n".join(lines)


class ResearchAgent(BaseAgent):
    """Agent 1: Researches the web + ArXiv and produces the top-5 weekly brief."""

    def __init__(
        self,
        tavily_tool: TavilySearchTool | None = None,
        arxiv_tool: ArxivSearchTool | None = None,
        exclusion_filter: ExclusionFilter | None = None,
        deduplicator: SemanticDeduplicator | None = None,
        scorer: ViralityScorer | None = None,
    ):
        super().__init__(name="research")
        self.tavily_tool = tavily_tool or TavilySearchTool()
        self.arxiv_tool = arxiv_tool or ArxivSearchTool()
        self.exclusion_filter = exclusion_filter or ExclusionFilter()
        self.deduplicator = deduplicator or SemanticDeduplicator()
        self.scorer = scorer or ViralityScorer()
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(ResearchState)
        workflow.add_node("search", self._node_search)
        workflow.add_node("filter", self._node_filter)
        workflow.add_node("deduplicate", self._node_deduplicate)
        workflow.add_node("score", self._node_score)
        workflow.add_node("generate_brief", self._node_generate_brief)

        workflow.set_entry_point("search")
        workflow.add_edge("search", "filter")
        workflow.add_edge("filter", "deduplicate")
        workflow.add_edge("deduplicate", "score")
        workflow.add_edge("score", "generate_brief")
        workflow.add_edge("generate_brief", END)

        return workflow.compile()

    def _node_search(self, state: ResearchState) -> dict[str, Any]:
        self.logger.info("Node: search started")
        tavily_results, calls_used = self.tavily_tool.search_all_configured()
        arxiv_results = self.arxiv_tool.search(days_lookback=7)
        combined = tavily_results + arxiv_results
        self.logger.info(
            "Node: search completed",
            tavily_count=len(tavily_results),
            arxiv_count=len(arxiv_results),
            total=len(combined),
        )
        return {"raw_results": combined, "tavily_calls_used": calls_used}

    def _node_filter(self, state: ResearchState) -> dict[str, Any]:
        self.logger.info("Node: filter started")
        filtered = self.exclusion_filter.filter_results(state.get("raw_results", []))
        return {"filtered_results": filtered}

    def _node_deduplicate(self, state: ResearchState) -> dict[str, Any]:
        self.logger.info("Node: deduplicate started")
        merged = self.deduplicator.deduplicate(state.get("filtered_results", []))
        return {"merged_results": merged}

    def _node_score(self, state: ResearchState) -> dict[str, Any]:
        self.logger.info("Node: score started")
        scored = self.scorer.score_and_rank(state.get("merged_results", []), top_n=5)
        return {"scored_ideas": scored}

    def _node_generate_brief(self, state: ResearchState) -> dict[str, Any]:
        self.logger.info("Node: generate_brief started")
        scored_ideas = state.get("scored_ideas", [])
        if not scored_ideas:
            raise RuntimeError("No scored ideas produced; cannot generate weekly brief.")

        week_num, year = get_current_week()
        start_dt, end_dt = get_last_7_days()

        brief = WeeklyBrief(
            week_number=week_num,
            year=year,
            date_range_start=start_dt,
            date_range_end=end_dt,
            ideas=scored_ideas,
            total_results_searched=len(state.get("raw_results", [])),
            total_after_filtering=len(state.get("merged_results", [])),
            tavily_calls_used=state.get("tavily_calls_used", 0),
        )
        brief_md = format_brief_markdown(brief)

        self.write_state("brief.json", brief)
        self.write_state("brief.md", brief_md)
        self.update_pipeline_state(
            stage="BRIEF_READY",
            week_folder=brief.folder_name,
            ideas_count=len(brief.ideas),
        )
        return {"brief": brief, "brief_markdown": brief_md}

    async def run(self, **kwargs) -> WeeklyBrief:
        """Execute the full Agent 1 research pipeline."""
        self.update_pipeline_state(stage="RESEARCHING")
        final_state = await self.graph.ainvoke({"error": None})
        return final_state["brief"]
