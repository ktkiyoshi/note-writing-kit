from dataclasses import dataclass


@dataclass
class Block:
    block_id: str
    type: str
    text: str
    children: list["Block"]


@dataclass
class DiaryPage:
    page_id: str
    date: str
    title: str
    tags: list[str]
    text: str
    daily_summary: str


@dataclass
class DailySummary:
    date: str
    title: str
    tags: list[str]
    summary: str
    body: str


@dataclass
class TagSummary:
    tag: str
    summary: str


@dataclass
class OverallSummary:
    highlights: str
    trends: str
    actions: str
