from __future__ import annotations

import time
from typing import Any

import requests


class NotionClient:
    def __init__(self, token: str, notion_version: str = "2022-06-28"):
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "Notion-Version": notion_version,
                "Content-Type": "application/json",
            }
        )

    def query_database(
        self, database_id: str, start_date: str, end_date: str, tags: list[str] | None = None
    ) -> list[dict[str, Any]]:
        url = f"https://api.notion.com/v1/databases/{database_id}/query"
        filters: list[dict[str, Any]] = [
            {"property": "Date", "date": {"on_or_after": start_date}},
            {"property": "Date", "date": {"on_or_before": end_date}},
        ]
        if tags:
            filters.append(
                {
                    "or": [
                        {"property": "Tag", "multi_select": {"contains": tag}} for tag in tags
                    ]
                }
            )
        payload = {"filter": {"and": filters}, "sorts": [{"property": "Date", "direction": "ascending"}]}
        results: list[dict[str, Any]] = []
        while True:
            response = self._session.post(url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            results.extend(data.get("results", []))
            if not data.get("has_more"):
                break
            payload["start_cursor"] = data.get("next_cursor")
            time.sleep(0.2)
        return results

    def get_block_children(self, block_id: str) -> list[dict[str, Any]]:
        url = f"https://api.notion.com/v1/blocks/{block_id}/children"
        results: list[dict[str, Any]] = []
        params: dict[str, str] = {}
        while True:
            response = self._session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            results.extend(data.get("results", []))
            if not data.get("has_more"):
                break
            params["start_cursor"] = data.get("next_cursor")
            time.sleep(0.2)
        return results
