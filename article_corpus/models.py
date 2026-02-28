from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ArticlePage:
    page_id: str
    publish_date: str
    publish_date_source: str | None
    title: str
    types: list[str]
    url: str | None
    text: str


@dataclass
class ArticleIndexRecord:
    path: str
    title: str
    publish_date: str
    types: list[str]
    url: str | None
    notion_page_id: str
