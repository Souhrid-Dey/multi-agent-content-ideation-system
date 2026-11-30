"""
Base agent class — all agents inherit from this.
Provides: logging, error handling, retry logic, state read/write.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from src.utils.date_utils import get_week_folder_name
from src.utils.logger import get_logger


class BaseAgent(ABC):
    """Abstract base for all three agents."""

    def __init__(self, name: str):
        self.name = name
        self.logger = get_logger(f"agent.{name}")
        self.state_root = Path("state")
        self.state_root.mkdir(exist_ok=True)

    @property
    def week_folder(self) -> Path:
        folder = self.state_root / "weeks" / get_week_folder_name()
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def read_state(self, filename: str) -> dict | None:
        """Read a JSON state file from the week folder."""
        path = self.week_folder / filename
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return None

    def write_state(self, filename: str, data: Any) -> None:
        """Write JSON or string data to the week folder."""
        path = self.week_folder / filename
        if isinstance(data, str):
            path.write_text(data, encoding="utf-8")
        elif hasattr(data, "model_dump"):
            path.write_text(
                json.dumps(data.model_dump(mode="json"), indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        else:
            path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        self.logger.info("State written", file=filename, path=str(path))

    def update_pipeline_state(self, stage: str, **kwargs) -> None:
        """Update the global pipeline state tracker."""
        state_file = self.state_root / "current_week.json"
        current = {}
        if state_file.exists():
            current = json.loads(state_file.read_text(encoding="utf-8"))
        current.update({"stage": stage, "agent": self.name, **kwargs})
        state_file.write_text(json.dumps(current, indent=2, default=str), encoding="utf-8")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    async def _call_with_retry(self, fn, *args, **kwargs):
        """Call any async function with exponential backoff retry."""
        return await fn(*args, **kwargs)

    @abstractmethod
    async def run(self, **kwargs) -> Any:
        """Main agent entrypoint — must be implemented by subclass."""
        ...
