from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from .block_parser import fetch_blocks_recursive
from .config import load_config
from .formatter import format_summary, write_summary_file
from .models import DailySummary, DiaryPage, TagSummary
from .notion_client import NotionClient
from .summarizer import ManualSummarizer, OpenAISummarizer, Summarizer
from .text_renderer import render_blocks


def _extract_title(properties: dict) -> str:
    for prop in properties.values():
        if prop.get("type") == "title":
            title_items = prop.get("title", [])
            title = "".join(item.get("plain_text", "") for item in title_items)
            return title or "(no title)"
    return "(no title)"


def _extract_tags(properties: dict) -> list[str]:
    tag_prop = properties.get("Tag")
    if not tag_prop:
        return []
    return [item.get("name", "") for item in tag_prop.get("multi_select", []) if item.get("name")]


def _extract_date(properties: dict) -> str:
    date_prop = properties.get("Date", {})
    date_data = date_prop.get("date", {})
    date_str = date_data.get("start", "")
    return date_str[:10]


def _build_diary_pages(client: NotionClient, pages: list[dict]) -> list[DiaryPage]:
    diary_pages: list[DiaryPage] = []
    for page in pages:
        properties = page.get("properties", {})
        date = _extract_date(properties)
        title = _extract_title(properties)
        tags = _extract_tags(properties)
        blocks = fetch_blocks_recursive(client, page["id"])
        text = render_blocks(blocks)
        diary_pages.append(
            DiaryPage(
                page_id=page["id"],
                date=date,
                title=title,
                tags=tags,
                text=text,
                daily_summary="",
            )
        )
    return diary_pages


def _summarize(
    summarizer: Summarizer,
    diary_pages: list[DiaryPage],
) -> tuple[list[DailySummary], list[TagSummary]]:
    daily_summaries: list[DailySummary] = []
    by_tag: dict[str, list[DailySummary]] = defaultdict(list)
    for page in diary_pages:
        summary_text = summarizer.summarize_daily(page.text, {"date": page.date, "title": page.title})
        daily = DailySummary(
            date=page.date,
            title=page.title,
            tags=page.tags,
            summary=summary_text,
            body=page.text,
        )
        daily_summaries.append(daily)
        for tag in page.tags:
            by_tag[tag].append(daily)
    tag_summaries = [
        TagSummary(tag=tag, summary=summarizer.summarize_by_tag(tag, summaries))
        for tag, summaries in sorted(by_tag.items())
    ]
    return daily_summaries, tag_summaries


def main() -> None:
    parser = argparse.ArgumentParser(description="Notion diary summary tool")
    parser.add_argument("--start", required=True, help="Start date YYYY-MM-DD")
    parser.add_argument("--end", required=True, help="End date YYYY-MM-DD")
    parser.add_argument("--out", default="./out_diaries", help="Output directory")
    parser.add_argument(
        "--summarizer", default="manual", choices=["manual", "openai"], help="Summarizer backend"
    )
    parser.add_argument(
        "--tags",
        default="",
        help="Comma-separated tag names to filter (OR semantics)",
    )
    args = parser.parse_args()

    config = load_config()
    client = NotionClient(config.notion_token)
    tag_list = [tag.strip() for tag in args.tags.split(",") if tag.strip()]
    pages = client.query_database(config.notion_database_id, args.start, args.end, tag_list)
    diary_pages = _build_diary_pages(client, pages)

    summarizer: Summarizer
    if args.summarizer == "openai":
        if not config.summary_api_key:
            raise RuntimeError("SUMMARY_API_KEY is required for openai summarizer")
        summarizer = OpenAISummarizer(api_key=config.summary_api_key)
    else:
        summarizer = ManualSummarizer()

    daily_summaries, tag_summaries = _summarize(summarizer, diary_pages)
    overall = summarizer.summarize_overall(daily_summaries)
    content = format_summary(
        args.start,
        args.end,
        overall,
        tag_summaries,
        daily_summaries,
        tag_list,
    )
    path = write_summary_file(Path(args.out), args.start, args.end, content, tag_list)
    print(f"Wrote {path}")


if __name__ == "__main__":
    main()
