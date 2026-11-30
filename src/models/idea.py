"""Pydantic models for search results and scored ideas."""

from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, HttpUrl, Field


class RawResult(BaseModel):
    """A single result from any search source (Tavily or ArXiv)."""
    title: str
    summary: str
    source_name: str               # e.g. "Tavily", "ArXiv", "Reddit"
    url: str
    published_date: Optional[datetime] = None
    raw_score: Optional[float] = None  # Source-native engagement signal


class ScoredIdea(BaseModel):
    """A research result that has been scored and ranked."""
    rank: int = Field(ge=1, le=5)
    title: str
    summary: str = Field(description="2-3 sentence plain-English summary")
    why_viral: str = Field(description="1-2 sentences explaining viral potential")

    # Virality scoring (0-100)
    virality_score: float = Field(ge=0, le=100)
    novelty: float = Field(ge=0, le=10)
    practical_impact: float = Field(ge=0, le=10)
    visual_potential: float = Field(ge=0, le=10)
    discussion_factor: float = Field(ge=0, le=10)
    timeliness: float = Field(ge=0, le=10)
    score_label: str  # "🔥 High Viral Potential" / "⚡ Strong Potential" / "📌 Solid Pick"

    # Sources
    primary_url: str
    additional_urls: list[str] = Field(default_factory=list)
    platforms_found_on: list[str] = Field(default_factory=list)  # ["ArXiv", "Reddit", "YouTube"]
    category: str  # "LLM", "Computer Vision", "Agent", "Tools", etc.
