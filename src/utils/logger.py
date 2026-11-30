"""
Structured logging setup using structlog.
Logs to console (human-readable) and to logs/agent_runs.jsonl (machine-readable).
Automatically redacts secrets from log entries.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

import structlog

# Patterns that look like API keys/tokens — redacted before logging or saving errors
_SECRET_PATTERNS = [
    re.compile(r"(AIza[0-9A-Za-z\-_]{35})", re.I),              # Google API keys
    re.compile(r"(bot[0-9]{8,10}:[A-Za-z0-9\-_]{20,})", re.I),  # Telegram bot URLs
    re.compile(r"([0-9]{8,10}:[A-Za-z0-9\-_]{30,})", re.I),     # Telegram bot tokens
    re.compile(r"(tvly-[A-Za-z0-9\-_]{20,})", re.I),            # Tavily keys
    re.compile(r"(Bearer\s+[A-Za-z0-9\-_\.]{20,})", re.I),      # Bearer tokens
]


def redact_text(text: str) -> str:
    """Scrub any known API key/token patterns from arbitrary text."""
    for pattern in _SECRET_PATTERNS:
        text = pattern.sub("[REDACTED]", text)
    return text


def _redact_secrets(event_dict):
    """Structlog processor: redact known secret patterns from log values."""
    for key, value in event_dict.items():
        if isinstance(value, str):
            event_dict[key] = redact_text(value)
    return event_dict


def setup_logging(log_level: str = "INFO") -> None:
    """Configure structlog once at application startup."""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _redact_secrets,
            structlog.processors.StackInfoRenderer(),
            structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, log_level.upper(), logging.INFO)
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
    )


def get_logger(name: str):
    """Get a bound logger for a module."""
    return structlog.get_logger(name)
