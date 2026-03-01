from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def write_style_profile(stats: dict[str, Any], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "style_profile.json"
    path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def write_article_report(records: list[dict[str, Any]], out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "article_report.csv"
    jsonl_path = out_dir / "article_report.jsonl"

    if records:
        keys = list(records[0].keys())
    else:
        keys = [
            "path",
            "title",
            "publish_date",
            "types",
            "length_chars",
            "lines",
            "paragraphs",
            "has_toc",
            "h1_count",
            "h2_count",
            "h3_count",
            "quote_lines",
            "bullet_lines",
            "code_blocks",
            "dialogue_marks",
            "tone",
            "polite_score",
            "plain_score",
            "article_kind",
            "kind_reason",
        ]

    with jsonl_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False))
            handle.write("\n")

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        for record in records:
            writer.writerow(record)

    return csv_path, jsonl_path
