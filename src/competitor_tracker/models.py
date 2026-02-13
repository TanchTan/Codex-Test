from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass
class ChangelogEntry:
    competitor: str
    title: str
    url: str
    published_at: datetime | None
    content_hash: str
    content_text: str


@dataclass
class CompetitorConfig:
    name: str
    changelog_url: str
    list_item_selector: str
    link_selector: str
    title_selector: str | None = None
    time_selector: str | None = None
    content_selector: str = "article"
