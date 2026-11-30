"""
ArXiv Direct Search Tool (100% free, no API key required).
Searches cs.AI, cs.LG, cs.CL, stat.ML for papers published in the last 7 days.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import arxiv
import yaml

from src.models.idea import RawResult
from src.utils.date_utils import is_within_last_7_days
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ArxivSearchTool:
    """Direct ArXiv search using the official `arxiv` Python package."""

    def __init__(self, sources_config_path: Path | str = "config/sources.yaml"):
        self.sources_config = self._load_config(Path(sources_config_path))
        self.client = arxiv.Client(page_size=25, delay_seconds=3.0, num_retries=3)

    @staticmethod
    def _load_config(path: Path) -> dict[str, Any]:
        if path.exists():
            return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return {}

    def search(self, days_lookback: int = 7) -> list[RawResult]:
        """Search ArXiv for recent AI/ML papers matching configured categories & keywords."""
        cfg = self.sources_config.get("arxiv", {})
        categories = cfg.get("categories", ["cs.AI", "cs.LG", "cs.CL", "stat.ML"])
        keywords = cfg.get("keywords", ["large language model", "reasoning", "agent"])
        max_results = cfg.get("max_results", 20)

        cat_query = " OR ".join(f"cat:{c}" for c in categories)
        kw_query = " OR ".join(f'"{kw}"' for kw in keywords[:5])
        query = f"({cat_query}) AND ({kw_query})"

        logger.info("Executing ArXiv search", categories=categories, max_results=max_results)

        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )

        results: list[RawResult] = []
        try:
            for paper in self.client.results(search):
                pub_dt = paper.published
                if pub_dt.tzinfo is None:
                    pub_dt = pub_dt.replace(tzinfo=timezone.utc)

                if days_lookback == 7 and not is_within_last_7_days(pub_dt):
                    continue

                results.append(
                    RawResult(
                        title=paper.title.strip().replace("\n", " "),
                        summary=paper.summary.strip().replace("\n", " ")[:600],
                        source_name="ArXiv",
                        url=paper.entry_id,
                        published_date=pub_dt,
                        raw_score=None,
                    )
                )
        except Exception as exc:
            logger.warning("ArXiv search failed gracefully", error=str(exc))

        logger.info("ArXiv search completed", results_count=len(results))
        return results
