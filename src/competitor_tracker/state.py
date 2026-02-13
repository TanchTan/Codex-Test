from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .models import ChangelogEntry


@dataclass
class ChangeResult:
    competitor: str
    changed_entries: list[ChangelogEntry]


class StateStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.data = self._load()

    def _load(self) -> dict:
        if not self.path.exists():
            return {"entries": {}}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")

    def detect_changes(self, competitor: str, entries: list[ChangelogEntry]) -> ChangeResult:
        saved: dict[str, str] = self.data["entries"].get(competitor, {})
        changed = [entry for entry in entries if saved.get(entry.url) != entry.content_hash]
        self.data["entries"][competitor] = {entry.url: entry.content_hash for entry in entries}
        return ChangeResult(competitor=competitor, changed_entries=changed)
