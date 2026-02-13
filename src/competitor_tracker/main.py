from __future__ import annotations

import argparse
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .config import ensure_default_config, load_config
from .date_utils import week_end_date_str, week_window


def build_page_content(name: str, entries, summary: str | None) -> str:
    if not entries:
        return f"# {name}\n本周无更新"

    links = "\n".join([f"- {entry.title}：{entry.url}" for entry in entries])
    summary_block = summary or "（未生成 AI 总结：请配置 OPENAI_API_KEY）"
    return f"# {name}\n有更新，更新日志：\n{links}\n\n更新内容如下：\n{summary_block}".strip()


def run(config_path: Path, state_path: Path, dry_run: bool) -> None:
    from .fetcher import ChangelogFetcher
    from .ones_mcp import OnesMCPClient, OnesPage
    from .state import StateStore
    from .summarizer import AISummarizer

    ensure_default_config(config_path)
    config = load_config(config_path)
    tz = ZoneInfo(config.timezone)
    now = datetime.now(tz)
    start, end = week_window(now)

    fetcher = ChangelogFetcher()
    store = StateStore(state_path)

    openai_key = os.getenv("OPENAI_API_KEY")
    summarizer = AISummarizer(openai_key, config.openai_model) if openai_key else None

    mcp_command = os.getenv("ONES_MCP_COMMAND")
    if not dry_run and not mcp_command:
        raise RuntimeError("缺少 ONES_MCP_COMMAND：正式运行前请配置 ONES MCP 桥接命令。")
    ones_client = OnesMCPClient(mcp_command) if mcp_command and not dry_run else None

    title = f"竞品更新日志-{week_end_date_str(now, config.timezone)}"

    for competitor in config.competitors:
        entries = fetcher.fetch_entries(competitor)
        in_week = [
            entry
            for entry in entries
            if entry.published_at is None or (start <= entry.published_at.astimezone(tz) <= end)
        ]
        changes = store.detect_changes(competitor.name, in_week)
        summary = None
        if changes.changed_entries and summarizer:
            summary = summarizer.summarize(competitor.name, changes.changed_entries)
        content = build_page_content(competitor.name, changes.changed_entries, summary)

        if dry_run or not ones_client:
            print(f"[DRY RUN] Title: {title}\n{content}\n")
        else:
            result = ones_client.create_page(
                OnesPage(
                    title=title,
                    content=content,
                    wiki_group=config.wiki_group,
                    parent_page_id=config.ones_parent_page_id,
                )
            )
            print(f"Created ONES page for {competitor.name}: {result}")

    store.save()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Weekly competitor changelog tracker")
    parser.add_argument("--config", type=Path, default=Path("config.json"))
    parser.add_argument("--state", type=Path, default=Path("data/state.json"))
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run(args.config, args.state, args.dry_run)


if __name__ == "__main__":
    main()
