from __future__ import annotations

import json
from pathlib import Path

from .models import ArticleIndexRecord


def ensure_output_dirs(out_dir: Path) -> Path:
    articles_dir = out_dir / "articles"
    articles_dir.mkdir(parents=True, exist_ok=True)
    return articles_dir


def write_article_file(out_dir: Path, filename: str, content: str) -> Path:
    articles_dir = ensure_output_dirs(out_dir)
    path = articles_dir / filename
    path.write_text(content, encoding="utf-8")
    return path


def write_index(out_dir: Path, records: list[ArticleIndexRecord], rebuild: bool = False) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    index_path = out_dir / "index.jsonl"

    merged: dict[str, ArticleIndexRecord] = {}
    if not rebuild and index_path.exists():
        for line in index_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            data = json.loads(line)
            notion_page_id = data.get("notion_page_id")
            if not notion_page_id:
                continue
            merged[notion_page_id] = ArticleIndexRecord(
                path=data.get("path", ""),
                title=data.get("title", ""),
                publish_date=data.get("publish_date", ""),
                types=data.get("types", []),
                url=data.get("url"),
                notion_page_id=notion_page_id,
            )

    for record in records:
        merged[record.notion_page_id] = record

    with index_path.open("w", encoding="utf-8") as handle:
        for record in merged.values():
            handle.write(json.dumps(record.__dict__, ensure_ascii=False))
            handle.write("\n")
    return index_path
