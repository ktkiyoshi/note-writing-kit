from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import requests

from .models import DailySummary, OverallSummary


class Summarizer(Protocol):
    def summarize_daily(self, text: str, meta: dict[str, str]) -> str:
        ...

    def summarize_overall(self, daily_summaries: list[DailySummary]) -> OverallSummary:
        ...

    def summarize_by_tag(self, tag: str, daily_summaries: list[DailySummary]) -> str:
        ...


@dataclass
class ManualSummarizer:
    def summarize_daily(self, text: str, meta: dict[str, str]) -> str:
        return ""

    def summarize_overall(self, daily_summaries: list[DailySummary]) -> OverallSummary:
        return OverallSummary(highlights="", trends="", actions="")

    def summarize_by_tag(self, tag: str, daily_summaries: list[DailySummary]) -> str:
        return ""


@dataclass
class OpenAISummarizer:
    api_key: str
    model: str = "gpt-4o-mini"

    def _call(self, messages: list[dict[str, str]]) -> str:
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={"model": self.model, "messages": messages},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    def summarize_daily(self, text: str, meta: dict[str, str]) -> str:
        system = (
            "You summarize a single day's diary entry. Keep it to a few short lines. "
            "Include main events, emotions or state, and insights or learnings."
        )
        user = f"Date: {meta.get('date','')}\nTitle: {meta.get('title','')}\n\n{text}"
        return self._call([{"role": "system", "content": system}, {"role": "user", "content": user}])

    def summarize_overall(self, daily_summaries: list[DailySummary]) -> OverallSummary:
        joined = "\n".join(
            f"- {item.date} ({item.title}): {item.summary}" for item in daily_summaries
        )
        system = (
            "You summarize the overall period based on daily summaries. "
            "Return three lines labeled Highlights, Trends, Actions."
        )
        user = f"Daily summaries:\n{joined}\n\nReturn:\nHighlights: ...\nTrends: ...\nActions: ..."
        content = self._call([{"role": "system", "content": system}, {"role": "user", "content": user}])
        highlights = ""
        trends = ""
        actions = ""
        for line in content.splitlines():
            line = line.strip()
            if line.lower().startswith("highlights:"):
                highlights = line.split(":", 1)[1].strip()
            elif line.lower().startswith("trends:"):
                trends = line.split(":", 1)[1].strip()
            elif line.lower().startswith("actions:"):
                actions = line.split(":", 1)[1].strip()
        return OverallSummary(highlights=highlights, trends=trends, actions=actions)

    def summarize_by_tag(self, tag: str, daily_summaries: list[DailySummary]) -> str:
        joined = "\n".join(f"- {item.date} ({item.title}): {item.summary}" for item in daily_summaries)
        system = (
            "You summarize diary entries for a single tag. Keep it concise, a few lines at most."
        )
        user = f"Tag: {tag}\nEntries:\n{joined}"
        return self._call([{"role": "system", "content": system}, {"role": "user", "content": user}])
