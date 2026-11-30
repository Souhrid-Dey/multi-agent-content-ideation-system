"""
LLM-based Virality Scoring Tool for Agent 1 (Research Agent).
Sends all filtered/deduplicated stories to Gemini in a single batch call,
computes weighted virality scores (0-100), and ranks the top 5 ideas.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import google.generativeai as genai
import yaml
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import settings
from src.models.idea import ScoredIdea
from src.prompts.all_prompts import RESEARCH_SCORING_PROMPT
from src.tools.deduplication import MergedResult
from src.utils.logger import get_logger

logger = get_logger(__name__)


def sanitize_text(text: str, max_len: int = 500) -> str:
    """Strip control characters and truncate external text before LLM prompt insertion."""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_len]


class ViralityScorer:
    """Scores and ranks deduplicated research results for LinkedIn/Instagram virality."""

    def __init__(
        self,
        api_key: str | None = None,
        weights_config_path: Path | str = "config/scoring_weights.yaml",
        model_name: str | None = None,
    ):
        self.api_key = api_key or settings.gemini_api_key
        self.model_name = model_name or settings.gemini_model
        cfg = self._load_config(Path(weights_config_path)).get("scoring", {})
        self.weights: dict[str, float] = cfg.get(
            "weights",
            {
                "novelty": 0.25,
                "practical_impact": 0.25,
                "visual_potential": 0.20,
                "discussion_factor": 0.15,
                "timeliness": 0.15,
            },
        )
        self.labels: dict[str, int] = cfg.get(
            "labels",
            {"high_viral": 80, "medium_viral": 60, "low_viral": 40, "skip": 40},
        )
        self.max_boost: float = float(cfg.get("engagement_boost", {}).get("max_boost", 10))
        self.boost_enabled: bool = bool(cfg.get("engagement_boost", {}).get("enabled", True))

    @staticmethod
    def _load_config(path: Path) -> dict[str, Any]:
        if path.exists():
            return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return {}

    def calculate_virality_score(
        self,
        novelty: float,
        practical_impact: float,
        visual_potential: float,
        discussion_factor: float,
        timeliness: float,
        platforms_count: int = 1,
        raw_score: float | None = None,
    ) -> float:
        """Compute composite 0-100 virality score using configured weights."""

        def clamp(v: float) -> float:
            return max(0.0, min(10.0, float(v)))

        base = (
            clamp(novelty) * self.weights["novelty"]
            + clamp(practical_impact) * self.weights["practical_impact"]
            + clamp(visual_potential) * self.weights["visual_potential"]
            + clamp(discussion_factor) * self.weights["discussion_factor"]
            + clamp(timeliness) * self.weights["timeliness"]
        ) * 10.0

        boost = 0.0
        if self.boost_enabled:
            # Multi-platform presence and high search relevance add up to max_boost points
            platform_bonus = max(0, platforms_count - 1) * 3.0
            relevance_bonus = (raw_score * 4.0) if raw_score is not None else 0.0
            boost = min(self.max_boost, platform_bonus + relevance_bonus)

        return round(min(100.0, max(0.0, base + boost)), 2)

    def get_score_label(self, score: float) -> str:
        if score >= self.labels.get("high_viral", 80):
            return "🔥 High Viral Potential"
        if score >= self.labels.get("medium_viral", 60):
            return "⚡ Strong Potential"
        return "📌 Solid Pick"

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10), reraise=True)
    def _call_gemini_batch(self, stories_payload: list[dict[str, Any]]) -> list[dict[str, Any]]:
        genai.configure(api_key=self.api_key)
        model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config={"response_mime_type": "application/json"},
        )
        prompt = RESEARCH_SCORING_PROMPT.format(
            stories_json=json.dumps(stories_payload, indent=2, ensure_ascii=False)
        )
        response = model.generate_content(prompt, request_options={"timeout": 90})
        text = response.text.strip()
        # Strip accidental markdown fences if any
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S)
        data = json.loads(text)
        if not isinstance(data, list):
            raise ValueError("Expected JSON array from Gemini scoring response")
        return data

    def score_and_rank(
        self,
        merged_results: list[MergedResult],
        top_n: int = 5,
        llm_scores: list[dict[str, Any]] | None = None,
    ) -> list[ScoredIdea]:
        """
        Score all merged results in a single LLM batch call and return top_n ScoredIdeas.
        Accepts optional `llm_scores` for deterministic unit testing.
        """
        if not merged_results:
            return []

        # Cap candidates sent to Gemini to keep token usage lean and latency fast (~15-30s)
        candidates = merged_results[:12]
        stories_payload = [
            {
                "index": idx,
                "title": sanitize_text(item.primary.title, 140),
                "summary": sanitize_text(item.primary.summary, 250),
                "platforms": item.platforms_found_on,
                "url": item.primary.url,
            }
            for idx, item in enumerate(candidates)
        ]

        if llm_scores is None:
            logger.info("Scoring candidates with Gemini", count=len(stories_payload))
            llm_scores = self._call_gemini_batch(stories_payload)

        # Map scores by index (or order fallback)
        score_by_idx: dict[int, dict[str, Any]] = {}
        for pos, entry in enumerate(llm_scores):
            idx = entry.get("index", pos)
            if isinstance(idx, int) and 0 <= idx < len(candidates):
                score_by_idx[idx] = entry

        scored_items: list[ScoredIdea] = []
        for idx, item in enumerate(candidates):
            s = score_by_idx.get(idx, {})
            novelty = float(s.get("novelty", 5.0))
            impact = float(s.get("practical_impact", 5.0))
            visual = float(s.get("visual_potential", 5.0))
            discussion = float(s.get("discussion_factor", 5.0))
            timeliness = float(s.get("timeliness", 5.0))

            total = self.calculate_virality_score(
                novelty=novelty,
                practical_impact=impact,
                visual_potential=visual,
                discussion_factor=discussion,
                timeliness=timeliness,
                platforms_count=len(item.platforms_found_on),
                raw_score=item.primary.raw_score,
            )

            scored_items.append(
                ScoredIdea(
                    rank=1,  # Assigned after sorting
                    title=item.primary.title,
                    summary=str(s.get("summary", item.primary.summary[:240])),
                    why_viral=str(
                        s.get(
                            "why_viral",
                            "Relevant AI/Data Science development with strong community interest.",
                        )
                    ),
                    virality_score=total,
                    novelty=max(0.0, min(10.0, novelty)),
                    practical_impact=max(0.0, min(10.0, impact)),
                    visual_potential=max(0.0, min(10.0, visual)),
                    discussion_factor=max(0.0, min(10.0, discussion)),
                    timeliness=max(0.0, min(10.0, timeliness)),
                    score_label=self.get_score_label(total),
                    primary_url=item.primary.url,
                    additional_urls=item.additional_urls,
                    platforms_found_on=item.platforms_found_on,
                    category=str(s.get("category", "AI")),
                )
            )

        scored_items.sort(key=lambda x: x.virality_score, reverse=True)
        top_items = scored_items[:top_n]
        for rank_idx, idea in enumerate(top_items, start=1):
            idea.rank = rank_idx

        logger.info("Virality scoring complete", top_count=len(top_items))
        return top_items
