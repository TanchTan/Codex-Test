from __future__ import annotations

import hashlib
from datetime import datetime
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from dateutil import parser as date_parser

from .models import ChangelogEntry, CompetitorConfig


class ChangelogFetcher:
    def __init__(self, timeout_seconds: int = 20) -> None:
        self.timeout_seconds = timeout_seconds

    def fetch_entries(self, competitor: CompetitorConfig) -> list[ChangelogEntry]:
        response = requests.get(competitor.changelog_url, timeout=self.timeout_seconds)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        entries: list[ChangelogEntry] = []
        seen_urls: set[str] = set()

        for block in soup.select(competitor.list_item_selector):
            anchor = block.select_one(competitor.link_selector)
            if not anchor or not anchor.get("href"):
                continue
            url = urljoin(competitor.changelog_url, anchor.get("href"))
            if url in seen_urls:
                continue
            seen_urls.add(url)

            title = self._extract_title(block, anchor, competitor)
            published_at = self._extract_time(block, competitor)
            content = self._fetch_detail_content(url, competitor)
            entries.append(
                ChangelogEntry(
                    competitor=competitor.name,
                    title=title,
                    url=url,
                    published_at=published_at,
                    content_hash=self._hash_content(content),
                    content_text=content,
                )
            )

        return entries

    def _fetch_detail_content(self, url: str, competitor: CompetitorConfig) -> str:
        resp = requests.get(url, timeout=self.timeout_seconds)
        resp.raise_for_status()
        detail = BeautifulSoup(resp.text, "html.parser")
        node = detail.select_one(competitor.content_selector)
        text = node.get_text("\n", strip=True) if node else detail.get_text("\n", strip=True)
        return text

    @staticmethod
    def _extract_title(block: BeautifulSoup, anchor, competitor: CompetitorConfig) -> str:
        if competitor.title_selector:
            node = block.select_one(competitor.title_selector)
            if node:
                return node.get_text(strip=True)
        return anchor.get_text(strip=True)

    @staticmethod
    def _extract_time(block: BeautifulSoup, competitor: CompetitorConfig) -> datetime | None:
        if not competitor.time_selector:
            return None
        node = block.select_one(competitor.time_selector)
        if not node:
            return None
        raw = node.get("datetime") or node.get_text(strip=True)
        try:
            return date_parser.parse(raw)
        except (ValueError, TypeError, OverflowError):
            return None

    @staticmethod
    def _hash_content(content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()
