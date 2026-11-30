"""Date utility helpers."""

from __future__ import annotations
from datetime import datetime, timedelta, timezone


def get_current_week() -> tuple[int, int]:
    """Return (week_number, year) for the current date (ISO week)."""
    now = datetime.now(tz=timezone.utc)
    iso = now.isocalendar()
    return iso.week, iso.year


def get_week_folder_name() -> str:
    """Return folder name string like 'Week48_2026'."""
    week, year = get_current_week()
    return f"Week{week:02d}_{year}"


def get_last_7_days() -> tuple[datetime, datetime]:
    """Return (start, end) datetimes for the last 7 days window."""
    end = datetime.now(tz=timezone.utc)
    start = end - timedelta(days=7)
    return start, end


def is_within_last_7_days(dt: datetime) -> bool:
    """Check if a datetime falls within the last 7 days."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    start, end = get_last_7_days()
    return start <= dt <= end
