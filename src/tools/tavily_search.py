"""
Tavily Search Tool with monthly budget tracking and 24-hour result caching.
Keeps usage strictly under 500 calls/month (free tier = 1000).
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml
from tavily import TavilyClient
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import settings
from src.models.idea import RawResult
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TavilyBudgetExceededError(RuntimeError):
    """Raised when monthly Tavily API call limit is reached."""


class TavilySearchTool:
    """Wrapper around TavilyClient with caching and monthly budget enforcement."""

    def __init__(
        self,
        api_key: str | None = None,
        state_dir: Path | str = "state",
        sources_config_path: Path | str = "config/sources.yaml",
    ):
        self.api_key = api_key or settings.tavily_api_key
        self.client = TavilyClient(api_key=self.api_key)
        self.state_dir = Path(state_dir)
        self.cache_dir = self.state_dir / "cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.usage_file = self.state_dir / "tavily_usage.json"
        self.sources_config = self._load_sources_config(Path(sources_config_path))

    @staticmethod
    def _load_sources_config(path: Path) -> dict[str, Any]:
        if path.exists():
            return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        return {}

    def _get_current_month_key(self) -> str:
        return datetime.now(tz=timezone.utc).strftime("%Y-%m")

    def _load_usage(self) -> dict[str, int]:
        if self.usage_file.exists():
            try:
                return json.loads(self.usage_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {}
        return {}

    def _save_usage(self, usage: dict[str, int]) -> None:
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.usage_file.write_text(json.dumps(usage, indent=2), encoding="utf-8")

    def get_monthly_calls(self) -> int:
        usage = self._load_usage()
        return usage.get(self._get_current_month_key(), 0)

    def _check_and_increment_budget(self) -> int:
        month_key = self._get_current_month_key()
        usage = self._load_usage()
        current_calls = usage.get(month_key, 0)

        if current_calls >= settings.tavily_block_threshold:
            raise TavilyBudgetExceededError(
                f"Tavily monthly budget exceeded ({current_calls}/{settings.tavily_block_threshold}). "
                "Blocking API call to preserve free tier."
            )

        if current_calls >= settings.tavily_warn_threshold:
            logger.warning(
                "Approaching Tavily monthly budget",
                calls_used=current_calls,
                block_at=settings.tavily_block_threshold,
            )

        usage[month_key] = current_calls + 1
        self._save_usage(usage)
        return usage[month_key]

    def _cache_path(self, query: str) -> Path:
        digest = hashlib.sha256(query.encode("utf-8")).hexdigest()[:16]
        return self.cache_dir / f"tavily_{digest}.json"

    def _read_cache(self, query: str, max_age_hours: int = 24) -> list[dict] | None:
        path = self._cache_path(query)
        if not path.exists():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            cached_at = datetime.fromisoformat(payload["cached_at"])
            if datetime.now(tz=timezone.utc) - cached_at < timedelta(hours=max_age_hours):
                logger.info("Tavily cache hit", query=query[:60])
                return payload["results"]
        except (KeyError, ValueError, json.JSONDecodeError):
            return None
        return None

    def _write_cache(self, query: str, results: list[dict]) -> None:
        path = self._cache_path(query)
        payload = {
            "query": query,
            "cached_at": datetime.now(tz=timezone.utc).isoformat(),
            "results": results,
        }
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10), reraise=True)
    def _execute_search(self, query: str, max_results: int, days: int, search_depth: str) -> dict:
        return self.client.search(
            query=query,
            search_depth=search_depth,
            max_results=max_results,
            days=days,
            include_answer=False,
        )

    def search(self, query: str, use_cache: bool = True) -> list[RawResult]:
        """Execute a single Tavily search query and return normalized RawResult items."""
        tavily_cfg = self.sources_config.get("tavily", {})
        max_results = tavily_cfg.get("max_results_per_query", 10)
        days = tavily_cfg.get("days_lookback", 7)
        search_depth = tavily_cfg.get("search_depth", "advanced")

        raw_items = self._read_cache(query) if use_cache else None
        if raw_items is None:
            calls_used = self._check_and_increment_budget()
            logger.info("Executing Tavily search", query=query[:60], monthly_calls=calls_used)
            response = self._execute_search(
                query=query,
                max_results=max_results,
                days=days,
                search_depth=search_depth,
            )
            raw_items = response.get("results", [])
            if use_cache:
                self._write_cache(query, raw_items)

        results: list[RawResult] = []
        for item in raw_items:
            pub_dt = None
            raw_date = item.get("published_date")
            if raw_date:
                try:
                    pub_dt = datetime.fromisoformat(str(raw_date).replace("Z", "+00:00"))
                except ValueError:
                    pub_dt = None

            results.append(
                RawResult(
                    title=item.get("title", "").strip(),
                    summary=item.get("content", "").strip(),
                    source_name="Tavily",
                    url=item.get("url", ""),
                    published_date=pub_dt,
                    raw_score=item.get("score"),
                )
            )
        return results

    def search_all_configured(self, use_cache: bool = True) -> tuple[list[RawResult], int]:
        """Run all 4 configured queries from config/sources.yaml."""
        queries = self.sources_config.get("tavily", {}).get("queries", [])
        all_results: list[RawResult] = []
        calls_before = self.get_monthly_calls()

        for q in queries:
            all_results.extend(self.search(q, use_cache=use_cache))

        calls_used = self.get_monthly_calls() - calls_before
        return all_results, calls_used
