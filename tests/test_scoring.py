"""TC-05: Tests for virality scoring formula and top-5 ranking."""

import pytest

from src.models.idea import RawResult
from src.tools.deduplication import MergedResult
from src.tools.scoring import ViralityScorer


@pytest.mark.unit
def test_scores_in_valid_range_and_sorted():
    """TC-05: All virality scores are bounded 0-100 and top 5 are sorted descending."""
    scorer = ViralityScorer(api_key="test_key")

    merged = [
        MergedResult(
            primary=RawResult(
                title=f"AI Story {i}",
                summary=f"Detailed summary {i}",
                source_name="Tavily",
                url=f"https://example.com/{i}",
                raw_score=0.5 + i * 0.04,
            ),
            platforms_found_on=["Tavily"] if i % 2 == 0 else ["Tavily", "Reddit"],
        )
        for i in range(8)
    ]

    mock_llm_scores = [
        {
            "index": i,
            "novelty": (i + 2) % 10,
            "practical_impact": 8.0,
            "visual_potential": 7.5,
            "discussion_factor": 6.5,
            "timeliness": 9.0,
            "summary": f"Clean summary {i}",
            "why_viral": f"Viral reason {i}",
            "category": "GenAI",
        }
        for i in range(8)
    ]

    top5 = scorer.score_and_rank(merged, top_n=5, llm_scores=mock_llm_scores)

    assert len(top5) == 5
    for idx, idea in enumerate(top5):
        assert 0.0 <= idea.virality_score <= 100.0
        assert idea.rank == idx + 1
    assert all(
        top5[i].virality_score >= top5[i + 1].virality_score for i in range(len(top5) - 1)
    )
