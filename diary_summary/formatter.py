from __future__ import annotations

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


def write_summary_file(output_dir: Path, start_date: str, end_date: str, content: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"summary_{start_date}_to_{end_date}.md"
    path = output_dir / filename
    path.write_text(content, encoding="utf-8")
    return path
