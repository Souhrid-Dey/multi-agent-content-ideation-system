"""
Filtering and Semantic Deduplication tools for Agent 1 (Research Agent).
- Excludes funding announcements, minor updates, job postings, and stale items.
- Deduplicates near-identical stories using Gemini embeddings + cosine similarity.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import google.generativeai as genai
import numpy as np
import yaml
from pydantic import BaseModel, Field
from sklearn.metrics.pairwise import cosine_similarity

from config.settings import settings
from src.models.idea import RawResult
from src.utils.date_utils import is_within_last_7_days
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MergedResult(BaseModel):
    """A deduplicated research result preserving all merged source URLs and platforms."""

    primary: RawResult
    additional_urls: list[str] = Field(default_factory=list)
    platforms_found_on: list[str] = Field(default_factory=list)


class ExclusionFilter:
    """Rule-based and date-based filter for raw search results."""

    def __init__(self, sources_config_path: Path | str = "config/sources.yaml"):
        cfg = self._load_config(Path(sources_config_path))
        exclusions = cfg.get("exclusions", {})
        self.blocked_keywords: list[str] = [
            kw.lower()
            for group in (
                exclusions.get("funding_keywords", []),
                exclusions.get("noise_keywords", []),
                exclusions.get("content_types_to_skip", []),
            )
            for kw in group
        ]

    @staticmethod
    def _load_config(path: Path) -> dict[str, Any]:
        if path.exists():
            return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return {}

    def is_excluded(self, result: RawResult) -> tuple[bool, str | None]:
        """Return (True, reason) if result should be excluded, else (False, None)."""
        if not result.title or not result.url:
            return True, "missing_title_or_url"

        text = f"{result.title} {result.summary}".lower()
        for kw in self.blocked_keywords:
            if kw.endswith("$"):
                matched = kw in text
            else:
                matched = re.search(rf"\b{re.escape(kw)}\b", text) is not None
            if matched:
                return True, f"blocked_keyword:{kw}"

        if result.published_date is not None and not is_within_last_7_days(result.published_date):
            return True, "older_than_7_days"

        return False, None

    def filter_results(self, results: list[RawResult]) -> list[RawResult]:
        """Filter out excluded results and log counts."""
        kept: list[RawResult] = []
        excluded_count = 0

        for item in results:
            excluded, reason = self.is_excluded(item)
            if excluded:
                excluded_count += 1
                logger.debug("Excluded result", title=item.title[:60], reason=reason)
            else:
                kept.append(item)

        logger.info(
            "Exclusion filtering complete",
            input_count=len(results),
            kept_count=len(kept),
            excluded_count=excluded_count,
        )
        return kept


class SemanticDeduplicator:
    """Deduplicates stories by URL and semantic similarity via Gemini embeddings."""

    def __init__(
        self,
        api_key: str | None = None,
        sources_config_path: Path | str = "config/sources.yaml",
    ):
        cfg = self._load_config(Path(sources_config_path))
        dedup_cfg = cfg.get("deduplication", {})
        self.threshold: float = float(dedup_cfg.get("similarity_threshold", 0.85))
        self.embedding_model: str = dedup_cfg.get("embedding_model", "models/gemini-embedding-001")
        self.api_key = api_key or settings.gemini_api_key

    @staticmethod
    def _load_config(path: Path) -> dict[str, Any]:
        if path.exists():
            return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return {}

    def _compute_embeddings(self, texts: list[str]) -> np.ndarray:
        """Compute embeddings in a single batch call via Gemini."""
        genai.configure(api_key=self.api_key)
        response = genai.embed_content(
            model=self.embedding_model,
            content=texts,
            task_type="SEMANTIC_SIMILARITY",
        )
        return np.array(response["embedding"], dtype=np.float32)

    @staticmethod
    def _detect_platform(result: RawResult) -> str:
        url_lower = result.url.lower()
        if "arxiv.org" in url_lower:
            return "ArXiv"
        if "reddit.com" in url_lower:
            return "Reddit"
        if "youtube.com" in url_lower or "youtu.be" in url_lower:
            return "YouTube"
        if "x.com" in url_lower or "twitter.com" in url_lower:
            return "X"
        if "github.com" in url_lower:
            return "GitHub"
        if "huggingface.co" in url_lower:
            return "HuggingFace"
        if "news.ycombinator.com" in url_lower:
            return "HackerNews"
        return result.source_name

    def deduplicate(
        self,
        results: list[RawResult],
        embeddings: np.ndarray | None = None,
    ) -> list[MergedResult]:
        """
        Merge exact URL duplicates and semantically similar stories (>= threshold).
        Accepts optional pre-computed embeddings for unit testing.
        """
        if not results:
            return []

        # Step 1: exact URL dedup
        seen_urls: set[str] = set()
        url_unique: list[RawResult] = []
        for item in results:
            norm_url = item.url.rstrip("/").lower()
            if norm_url not in seen_urls:
                seen_urls.add(norm_url)
                url_unique.append(item)

        if len(url_unique) == 1:
            platform = self._detect_platform(url_unique[0])
            return [MergedResult(primary=url_unique[0], platforms_found_on=[platform])]

        # Step 2: compute embeddings if not provided
        if embeddings is None:
            texts = [f"{r.title}. {r.summary[:300]}" for r in url_unique]
            try:
                embeddings = self._compute_embeddings(texts)
            except Exception as exc:
                logger.warning(
                    "Embedding call failed, falling back to URL-only dedup", error=str(exc)
                )
                return [
                    MergedResult(
                        primary=r,
                        platforms_found_on=[self._detect_platform(r)],
                    )
                    for r in url_unique
                ]

        sim_matrix = cosine_similarity(embeddings)
        visited: set[int] = set()
        merged: list[MergedResult] = []

        for i in range(len(url_unique)):
            if i in visited:
                continue
            visited.add(i)
            cluster_indices = [i]

            for j in range(i + 1, len(url_unique)):
                if j not in visited and sim_matrix[i][j] >= self.threshold:
                    visited.add(j)
                    cluster_indices.append(j)

            # Pick the richest item (longest summary) as primary
            cluster_items = [url_unique[idx] for idx in cluster_indices]
            cluster_items.sort(key=lambda r: len(r.summary), reverse=True)
            primary = cluster_items[0]

            additional_urls = [r.url for r in cluster_items[1:] if r.url != primary.url]
            platforms = list(dict.fromkeys(self._detect_platform(r) for r in cluster_items))

            merged.append(
                MergedResult(
                    primary=primary,
                    additional_urls=additional_urls,
                    platforms_found_on=platforms,
                )
            )

        logger.info(
            "Semantic deduplication complete",
            input_count=len(results),
            after_url_dedup=len(url_unique),
            final_count=len(merged),
        )
        return merged
