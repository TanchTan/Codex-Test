from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def week_window(now: datetime) -> tuple[datetime, datetime]:
    monday = now - timedelta(days=now.weekday())
    start = monday.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=6, hours=23, minutes=59, seconds=59)
    return start, end


def week_end_date_str(now: datetime, tz_name: str) -> str:
    tz = ZoneInfo(tz_name)
    local_now = now.astimezone(tz)
    _, end = week_window(local_now)
    return end.strftime("%Y/%m/%d")
