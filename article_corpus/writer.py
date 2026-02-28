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


def write_index(out_dir: Path, records: list[ArticleIndexRecord]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    index_path = out_dir / "index.jsonl"
    with index_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record.__dict__, ensure_ascii=False))
            handle.write("\n")
    return index_path
