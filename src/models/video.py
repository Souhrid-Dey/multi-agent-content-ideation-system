"""Pydantic models for Agent 3 video outputs."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class Caption(BaseModel):
    """A single caption entry (SRT format)."""
    index: int
    start_seconds: float
    end_seconds: float
    text: str


class VideoSpec(BaseModel):
    """Spec used to compose the video."""
    width: int = 1080
    height: int = 1920
    fps: int = 30
    background_color: tuple[int, int, int] = (15, 15, 35)   # Dark navy
    accent_color: tuple[int, int, int] = (100, 60, 200)      # Purple
    font_size: int = 48
    voice: str = "en-US-AriaNeural"


class VideoOutput(BaseModel):
    """Metadata about the generated video."""
    video_path: str
    captions_srt_path: str
    audio_path: str
    duration_seconds: float
    resolution: str
    file_size_mb: float
    hashtags: list[str]
    idea_title: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    agent_version: str = "1.0.0"
