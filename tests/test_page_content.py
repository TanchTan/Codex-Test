from datetime import datetime

from competitor_tracker.main import build_page_content
from competitor_tracker.models import ChangelogEntry


def test_build_page_content_no_updates():
    content = build_page_content("Pingcode", [], None)
    assert "本周无更新" in content


def test_build_page_content_with_updates():
    entries = [
        ChangelogEntry(
            competitor="Pingcode",
            title="更新1",
            url="https://example.com/1",
            published_at=datetime.now(),
            content_hash="h1",
            content_text="内容",
        )
    ]
    content = build_page_content("Pingcode", entries, "总结")
    assert "有更新" in content
    assert "https://example.com/1" in content
    assert "总结" in content


def test_build_page_content_with_updates_without_summary():
    entries = [
        ChangelogEntry(
            competitor="Pingcode",
            title="更新2",
            url="https://example.com/2",
            published_at=datetime.now(),
            content_hash="h2",
            content_text="内容2",
        )
    ]
    content = build_page_content("Pingcode", entries, None)
    assert "未生成 AI 总结" in content
