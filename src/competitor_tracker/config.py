from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .models import CompetitorConfig


@dataclass
class AppConfig:
    timezone: str
    wiki_group: str
    ones_parent_page_id: str
    openai_model: str
    competitors: list[CompetitorConfig]


DEFAULT_CONFIG = {
    "timezone": "Asia/Shanghai",
    "wiki_group": "Wiki组",
    "ones_parent_page_id": "ERq53tWT",
    "openai_model": "gpt-4.1",
    "competitors": [
        {
            "name": "Pingcode",
            "changelog_url": "https://blog.pingcode.com/tag/features/",
            "list_item_selector": "article, .post-item, .content-area article",
            "link_selector": "a",
            "title_selector": "h2, h3, .entry-title",
            "time_selector": "time",
            "content_selector": "article, .entry-content, .post-content",
        }
    ],
}


def load_config(path: Path) -> AppConfig:
    raw = json.loads(path.read_text(encoding="utf-8"))
    competitors = [CompetitorConfig(**item) for item in raw["competitors"]]
    return AppConfig(
        timezone=raw["timezone"],
        wiki_group=raw["wiki_group"],
        ones_parent_page_id=raw["ones_parent_page_id"],
        openai_model=raw.get("openai_model", "gpt-4.1"),
        competitors=competitors,
    )


def ensure_default_config(path: Path) -> None:
    if path.exists():
        return
    path.write_text(
        json.dumps(DEFAULT_CONFIG, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
