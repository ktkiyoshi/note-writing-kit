from __future__ import annotations

from typing import Any

from .notion_client import NotionClient


def fetch_blocks_recursive(client: NotionClient, block_id: str) -> list[dict[str, Any]]:
    blocks = client.get_block_children(block_id)
    for block in blocks:
        if block.get("has_children"):
            block["children"] = fetch_blocks_recursive(client, block["id"])
    return blocks
