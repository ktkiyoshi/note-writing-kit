from __future__ import annotations

import re
from pathlib import Path

from .models import DailySummary, OverallSummary, TagSummary


def format_summary(
    start_date: str,
    end_date: str,
    overall: OverallSummary,
    tag_summaries: list[TagSummary],
    daily_summaries: list[DailySummary],
    selected_tags: list[str],
) -> str:
    lines: list[str] = []
    lines.append(f"# Diary Summary ({start_date} to {end_date})")
    lines.append("")
    lines.append("## Overall")
    lines.append(f"- 期間: {start_date} to {end_date}")
    lines.append(f"- Tag: {', '.join(selected_tags) if selected_tags else '(all)'}")
    lines.append(f"- 件数: {len(daily_summaries)}")
    lines.append("")
    lines.append("## Daily Notes (compressed)")
    for daily in daily_summaries:
        lines.append(f"### {daily.date} — {daily.title}")
        lines.append(f"- Tags: {', '.join(daily.tags)}")
        lines.append(f"- Summary: {daily.summary}")
        if daily.body:
            lines.append("- Body:")
            lines.extend(f"  {line}" for line in daily.body.splitlines())
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


_UNSAFE_FILENAME_CHARS = re.compile(r'[\s/\\:*?"<>|]+')


def tag_suffix(selected_tags: list[str]) -> str:
    """Filename suffix for a tag filter: "all" without tags, else tags joined by "-".

    Tags keep the order given (duplicates dropped), so "育児,旅行" -> "育児-旅行".
    """
    unique_tags = list(dict.fromkeys(tag for tag in selected_tags if tag))
    if not unique_tags:
        return "all"
    return "-".join(_UNSAFE_FILENAME_CHARS.sub("_", tag) for tag in unique_tags)


def summary_filename(start_date: str, end_date: str, selected_tags: list[str]) -> str:
    return f"summary_{start_date}_to_{end_date}_{tag_suffix(selected_tags)}.md"


def write_summary_file(
    output_dir: Path,
    start_date: str,
    end_date: str,
    content: str,
    selected_tags: list[str],
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / summary_filename(start_date, end_date, selected_tags)
    path.write_text(content, encoding="utf-8")
    return path
