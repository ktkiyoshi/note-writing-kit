from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from .block_parser import fetch_blocks_recursive
from .config import load_config
from .formatter import format_article, slugify_title
from .models import ArticleIndexRecord, ArticlePage
from .notion_client import NotionClient
from .text_renderer import render_blocks
from .writer import ensure_output_dirs, write_article_file, write_index


def _extract_title(properties: dict[str, Any]) -> str:
    for prop in properties.values():
        if prop.get("type") == "title":
            title_items = prop.get("title", [])
            title = "".join(item.get("plain_text", "") for item in title_items)
            return title or "(no title)"
    return "(no title)"


def _extract_types(properties: dict[str, Any]) -> list[str]:
    type_prop = properties.get("Type")
    if not type_prop:
        return []
    prop_type = type_prop.get("type")
    if prop_type == "multi_select":
        return [item.get("name", "") for item in type_prop.get("multi_select", []) if item.get("name")]
    if prop_type == "select":
        selected = type_prop.get("select")
        name = selected.get("name") if selected else ""
        return [name] if name else []
    return []


def _extract_publish_date(properties: dict[str, Any], created_time: str) -> tuple[str, str | None]:
    date_prop = properties.get("Publish date")
    if date_prop and date_prop.get("type") == "date":
        date_data = date_prop.get("date") or {}
        start = date_data.get("start")
        if start:
            return start[:10], None
    if created_time:
        return created_time[:10], "created_time"
    return "", "created_time"


def _extract_url(properties: dict[str, Any]) -> str | None:
    url_prop = properties.get("URL")
    if url_prop and url_prop.get("type") == "url":
        return url_prop.get("url") or None
    return None


def _build_article_page(client: NotionClient, page: dict[str, Any]) -> ArticlePage:
    properties = page.get("properties", {})
    created_time = page.get("created_time", "")
    publish_date, publish_source = _extract_publish_date(properties, created_time)
    title = _extract_title(properties)
    types = _extract_types(properties)
    url = _extract_url(properties)
    blocks = fetch_blocks_recursive(client, page["id"])
    text = render_blocks(blocks)
    return ArticlePage(
        page_id=page["id"],
        publish_date=publish_date,
        publish_date_source=publish_source,
        title=title,
        types=types,
        url=url,
        text=text,
    )


def _build_index_record(filename: str, page: ArticlePage) -> ArticleIndexRecord:
    return ArticleIndexRecord(
        path=f"articles/{filename}",
        title=page.title,
        publish_date=page.publish_date,
        types=page.types,
        url=page.url,
        notion_page_id=page.page_id,
    )


def _get_type_property_kind(client: NotionClient, database_id: str) -> str | None:
    data = client.get_database(database_id)
    properties = data.get("properties", {})
    type_prop = properties.get("Type")
    if not type_prop:
        return None
    return type_prop.get("type")


def main() -> None:
    parser = argparse.ArgumentParser(description="Notion article corpus extractor")
    parser.add_argument("--start", help="Start date YYYY-MM-DD")
    parser.add_argument("--end", help="End date YYYY-MM-DD")
    parser.add_argument(
        "--types",
        default="",
        help="Comma-separated type names to filter (OR semantics)",
    )
    parser.add_argument("--out", default="./out_articles", help="Output directory")
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip fetching/writing when the target file already exists",
    )
    parser.add_argument(
        "--rebuild-index",
        action="store_true",
        help="Rebuild index.jsonl from this run only (overwrite existing index)",
    )
    args = parser.parse_args()

    config = load_config()
    client = NotionClient(config.notion_token)
    type_list = [name.strip() for name in args.types.split(",") if name.strip()]
    type_property_kind = _get_type_property_kind(client, config.notion_database_id)
    pages = client.query_database(
        config.notion_database_id,
        args.start,
        args.end,
        type_list,
        type_property_kind,
    )

    out_dir = Path(args.out)
    ensure_output_dirs(out_dir)

    records: list[ArticleIndexRecord] = []
    for page in pages:
        properties = page.get("properties", {})
        created_time = page.get("created_time", "")
        publish_date, publish_source = _extract_publish_date(properties, created_time)
        title = _extract_title(properties)
        types = _extract_types(properties)
        url = _extract_url(properties)
        slug = slugify_title(title)
        filename = f"{publish_date}_{slug}.md"
        target_path = out_dir / "articles" / filename

        if args.skip_existing and target_path.exists():
            article_stub = ArticlePage(
                page_id=page["id"],
                publish_date=publish_date,
                publish_date_source=publish_source,
                title=title,
                types=types,
                url=url,
                text="",
            )
            records.append(_build_index_record(filename, article_stub))
            continue

        article = _build_article_page(client, page)
        content = format_article(article)
        write_article_file(out_dir, filename, content)
        records.append(_build_index_record(filename, article))

    index_path = write_index(out_dir, records, rebuild=args.rebuild_index)
    print(f"Wrote {len(records)} articles")
    print(f"Index: {index_path}")


if __name__ == "__main__":
    main()
