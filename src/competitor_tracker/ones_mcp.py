from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass


@dataclass
class OnesPage:
    title: str
    content: str
    wiki_group: str
    parent_page_id: str


class OnesMCPClient:
    """Call an external MCP helper command to create ONES wiki pages.

    Set ONES_MCP_COMMAND to a shell command that accepts one JSON string argument.
    Example:
      export ONES_MCP_COMMAND='python scripts/ones_mcp_bridge.py'
    The command receives payload:
      {"action":"create_wiki_page","title":...,"content":...,"wiki_group":...,"parent_page_id":...}
    """

    def __init__(self, command: str) -> None:
        self.command = command

    def create_page(self, page: OnesPage) -> dict:
        payload = {
            "action": "create_wiki_page",
            "title": page.title,
            "content": page.content,
            "wiki_group": page.wiki_group,
            "parent_page_id": page.parent_page_id,
        }
        cmd = f"{self.command} '{json.dumps(payload, ensure_ascii=False)}'"
        completed = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=False)
        if completed.returncode != 0:
            raise RuntimeError(f"ONES MCP command failed: {completed.stderr.strip()}")
        if not completed.stdout.strip():
            return {"ok": True}
        return json.loads(completed.stdout)
