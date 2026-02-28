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
        cursor: str | None = None
        while True:
            request_payload = dict(payload)
            if cursor:
                request_payload["start_cursor"] = cursor
            response = self._request("post", url, json=request_payload)
            data = response.json()
            results.extend(data.get("results", []))
            if not data.get("has_more"):
                break
            cursor = data.get("next_cursor")
            time.sleep(0.2)
        return results

    def get_block_children(self, block_id: str) -> list[dict[str, Any]]:
        url = f"https://api.notion.com/v1/blocks/{block_id}/children"
        results: list[dict[str, Any]] = []
        params: dict[str, str] = {}
        while True:
            response = self._request("get", url, params=params)
            data = response.json()
            results.extend(data.get("results", []))
            if not data.get("has_more"):
                break
            params["start_cursor"] = data.get("next_cursor")
            time.sleep(0.2)
        return results

    def _request(self, method: str, url: str, **kwargs: Any) -> requests.Response:
        max_attempts = 5
        backoff = 0.5
        for attempt in range(1, max_attempts + 1):
            response = self._session.request(method, url, timeout=60, **kwargs)
            if response.status_code < 400:
                return response
            if response.status_code == 429 or response.status_code >= 500:
                retry_after = response.headers.get("Retry-After")
                sleep_seconds = float(retry_after) if retry_after else backoff
                time.sleep(sleep_seconds)
                backoff = min(backoff * 2, 8.0)
                continue
            response.raise_for_status()
        response.raise_for_status()
        return response
