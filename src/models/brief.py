"""Pydantic models for the weekly research brief."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from src.models.idea import ScoredIdea


class WeeklyBrief(BaseModel):
    """The full weekly research brief produced by Agent 1."""

    week_number: int = Field(ge=1, le=53)
    year: int
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    date_range_start: datetime
    date_range_end: datetime
    ideas: list[ScoredIdea] = Field(min_length=1, max_length=5)
    total_results_searched: int
    total_after_filtering: int
    tavily_calls_used: int
    agent_version: str = "1.0.0"

    @property
    def folder_name(self) -> str:
        return f"Week{self.week_number:02d}_{self.year}"

    @property
    def top_idea(self) -> ScoredIdea:
        return self.ideas[0]
