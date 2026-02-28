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

    def get_database(self, database_id: str) -> dict[str, Any]:
        url = f"https://api.notion.com/v1/databases/{database_id}"
        response = self._request("get", url)
        return response.json()

    def query_database(
        self,
        database_id: str,
        start_date: str | None,
        end_date: str | None,
        types: list[str] | None = None,
        type_property_kind: str | None = None,
    ) -> list[dict[str, Any]]:
        url = f"https://api.notion.com/v1/databases/{database_id}/query"
        type_filter = self._build_type_filter(types, type_property_kind)
        payloads: list[dict[str, Any]] = []

        if start_date or end_date:
            publish_filters: list[dict[str, Any]] = []
            if start_date:
                publish_filters.append(
                    {"property": "Publish date", "date": {"on_or_after": start_date}}
                )
            if end_date:
                publish_filters.append(
                    {"property": "Publish date", "date": {"on_or_before": end_date}}
                )
            if publish_filters:
                payloads.append(self._build_payload(publish_filters, type_filter))

            created_filters: list[dict[str, Any]] = [
                {"property": "Publish date", "date": {"is_empty": True}}
            ]
            if start_date:
                created_filters.append(
                    {"timestamp": "created_time", "created_time": {"on_or_after": start_date}}
                )
            if end_date:
                created_filters.append(
                    {"timestamp": "created_time", "created_time": {"on_or_before": end_date}}
                )
            payloads.append(self._build_payload(created_filters, type_filter))
        else:
            payloads.append(self._build_payload([], type_filter))

        results_by_id: dict[str, dict[str, Any]] = {}
        for payload in payloads:
            for page in self._query(url, payload):
                page_id = page.get("id")
                if page_id:
                    results_by_id[page_id] = page
        return list(results_by_id.values())

    def _build_type_filter(
        self, types: list[str] | None, type_property_kind: str | None
    ) -> dict[str, Any] | None:
        if not types:
            return None
        property_kind = type_property_kind or "multi_select"
        if property_kind == "select":
            return {
                "or": [
                    {"property": "Type", "select": {"equals": type_name}}
                    for type_name in types
                ]
            }
        return {
            "or": [
                {"property": "Type", "multi_select": {"contains": type_name}}
                for type_name in types
            ]
        }

    def _build_payload(
        self, base_filters: list[dict[str, Any]], type_filter: dict[str, Any] | None
    ) -> dict[str, Any]:
        filters = list(base_filters)
        if type_filter:
            filters.append(type_filter)
        payload: dict[str, Any] = {
            "sorts": [
                {"property": "Publish date", "direction": "ascending"},
                {"timestamp": "created_time", "direction": "ascending"},
            ]
        }
        if filters:
            payload["filter"] = {"and": filters}
        return payload

    def _query(self, url: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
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
            response = self._session.request(method, url, timeout=30, **kwargs)
            if response.status_code < 400:
                return response
            if response.status_code == 429 or response.status_code >= 500:
                retry_after = response.headers.get("Retry-After")
                sleep_seconds = float(retry_after) if retry_after else backoff
                time.sleep(sleep_seconds)
                backoff = min(backoff * 2, 8.0)
                continue
            if response.status_code == 400:
                raise RuntimeError(
                    f"Notion API 400 for {url}: {response.text}"
                )
            response.raise_for_status()
        response.raise_for_status()
        return response
