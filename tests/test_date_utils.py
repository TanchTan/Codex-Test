from datetime import datetime
from zoneinfo import ZoneInfo

from competitor_tracker.date_utils import week_end_date_str, week_window


def test_week_window():
    now = datetime(2025, 12, 19, 15, 0, tzinfo=ZoneInfo("Asia/Shanghai"))
    start, end = week_window(now)
    assert start.strftime("%Y-%m-%d %H:%M:%S") == "2025-12-15 00:00:00"
    assert end.strftime("%Y-%m-%d %H:%M:%S") == "2025-12-21 23:59:59"


def test_week_end_date_str():
    now = datetime(2025, 12, 19, 15, 0, tzinfo=ZoneInfo("Asia/Shanghai"))
    assert week_end_date_str(now, "Asia/Shanghai") == "2025/12/21"
