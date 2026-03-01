from __future__ import annotations

import argparse
import logging
from pathlib import Path
from statistics import mean, median
from typing import Any

from .article_kind_classifier import guess_kind
from .corpus_reader import dump_frontmatter, load_markdown
from .report_writer import write_article_report, write_style_profile
from .structure_analyzer import extract_features
from .tone_classifier import classify


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Analyze article corpus and generate style guide")
    parser.add_argument("--in", dest="in_dir", required=True, help="Input directory with markdown files")
    parser.add_argument("--out", dest="out_dir", required=True, help="Output directory for reports")
    parser.add_argument("--write-back", action="store_true", help="Write tone/kind back to YAML frontmatter")
    parser.add_argument(
        "--write-back-mode",
        default="keep",
        choices=["keep", "overwrite"],
        help="How to handle existing keys when writing back",
    )
    parser.add_argument("--analysis-version", default="v1", help="Analysis version string")
    parser.add_argument("--exclude-quote", action="store_true", default=True, help="Exclude quote lines")
    parser.add_argument(
        "--include-quote",
        action="store_true",
        help="Include quote lines in tone calculation",
    )
    parser.add_argument("--exclude-code", action="store_true", default=True, help="Exclude code blocks")
    parser.add_argument(
        "--include-code",
        action="store_true",
        help="Include code blocks in tone calculation",
    )
    parser.add_argument("--tone-threshold", type=float, default=1.5, help="Tone ratio threshold")
    parser.add_argument("--min-token", type=int, default=200, help="Minimum length for tone decision")
    parser.add_argument("--log-level", default="INFO", help="Log level (INFO/WARN/DEBUG)")
    parser.add_argument("--dry-run", action="store_true", help="Only analyze and report, do not write back")
    parser.add_argument("--backup", action="store_true", help="Create .bak files on write-back")

    args = parser.parse_args(argv)

    log_level = getattr(logging, args.log_level.upper(), logging.INFO)
    logging.basicConfig(level=log_level, format="[%(levelname)s] %(message)s")

    in_dir = Path(args.in_dir)
    out_dir = Path(args.out_dir)
    md_paths = sorted(in_dir.glob("*.md"))
    if not md_paths:
        logging.warning("No markdown files found in %s", in_dir)

    records: list[dict[str, Any]] = []
    tone_counts = {"polite": 0, "plain": 0, "mixed": 0, "unknown": 0}
    kind_counts = {"event": 0, "periodic": 0, "unknown": 0}
    lengths: list[int] = []
    h2_counts: list[int] = []
    paragraph_counts: list[int] = []
    h1_counts: list[int] = []
    h3_counts: list[int] = []
    quote_counts: list[int] = []
    bullet_counts: list[int] = []
    speech_counts: list[int] = []
    code_block_counts: list[int] = []
    toc_count = 0

    exclude_quote_flag = False if args.include_quote else args.exclude_quote
    exclude_code_flag = False if args.include_code else args.exclude_code

    for path in md_paths:
        doc = load_markdown(path)
        body = _remove_noise_lines(doc.body)
        exclude_quote = exclude_quote_flag
        exclude_code = exclude_code_flag
        tone_result = classify(
            body,
            exclude_quote=exclude_quote,
            exclude_code=exclude_code,
            threshold=args.tone_threshold,
            min_len=args.min_token,
        )
        features = extract_features(body)
        kind, kind_reason = guess_kind(features)

        tone_counts[tone_result.tone] = tone_counts.get(tone_result.tone, 0) + 1
        kind_counts[kind] = kind_counts.get(kind, 0) + 1
        lengths.append(int(features["length"]))
        h1_counts.append(int(features["h1"]))
        h3_counts.append(int(features["h3"]))
        quote_counts.append(int(features["quote_lines"]))
        bullet_counts.append(int(features["bullet_lines"]))
        speech_counts.append(int(features["speech_count"]))
        code_block_counts.append(1 if int(features.get("code_blocks", 0)) > 0 else 0)
        h2_counts.append(int(features["h2"]))
        paragraph_counts.append(int(features["paragraphs"]))
        if features.get("toc"):
            toc_count += 1

        record = {
            "path": str(path),
            "title": doc.frontmatter.get("title"),
            "publish_date": doc.frontmatter.get("publish_date"),
            "types": doc.frontmatter.get("types", []),
            "length_chars": int(features["length"]),
            "lines": len(body.splitlines()),
            "paragraphs": int(features["paragraphs"]),
            "has_toc": bool(features.get("toc")),
            "h1_count": int(features["h1"]),
            "h2_count": int(features["h2"]),
            "h3_count": int(features["h3"]),
            "quote_lines": int(features["quote_lines"]),
            "bullet_lines": int(features["bullet_lines"]),
            "code_blocks": int(features["code_blocks"]),
            "dialogue_marks": int(features["speech_count"]),
            "tone": tone_result.tone,
            "polite_score": tone_result.polite_score,
            "plain_score": tone_result.plain_score,
            "article_kind": kind,
            "kind_reason": kind_reason,
        }
        records.append(record)

        if args.write_back and not args.dry_run:
            _write_back(
                path,
                doc.frontmatter,
                body,
                tone_result.tone,
                kind,
                args.analysis_version,
                args.write_back_mode,
                args.backup,
            )

    stats = _build_stats(
        count=len(md_paths),
        tone_counts=tone_counts,
        kind_counts=kind_counts,
        lengths=lengths,
        h2_counts=h2_counts,
        paragraph_counts=paragraph_counts,
        h1_counts=h1_counts,
        h3_counts=h3_counts,
        quote_counts=quote_counts,
        bullet_counts=bullet_counts,
        speech_counts=speech_counts,
        code_block_counts=code_block_counts,
        toc_count=toc_count,
        threshold=args.tone_threshold,
        min_len=args.min_token,
        exclude_quote=exclude_quote_flag,
        exclude_code=exclude_code_flag,
    )

    write_style_profile(stats, out_dir)
    write_article_report(records, out_dir)

    logging.info("Processed %d articles", len(md_paths))


def _build_stats(
    *,
    count: int,
    tone_counts: dict[str, int],
    kind_counts: dict[str, int],
    lengths: list[int],
    h2_counts: list[int],
    paragraph_counts: list[int],
    h1_counts: list[int],
    h3_counts: list[int],
    quote_counts: list[int],
    bullet_counts: list[int],
    speech_counts: list[int],
    code_block_counts: list[int],
    toc_count: int,
    threshold: float,
    min_len: int,
    exclude_quote: bool,
    exclude_code: bool,
) -> dict[str, Any]:
    stats: dict[str, Any] = {
        "corpus_size": count,
        "tone_distribution": tone_counts,
        "kind_distribution": kind_counts,
        "toc_rate": toc_count / count if count else 0,
        "length_chars": _summary(lengths),
        "h2_count": _summary(h2_counts),
        "paragraphs": _summary(paragraph_counts),
        "h1": _summary(h1_counts),
        "h3": _summary(h3_counts),
        "quote_lines": _summary(quote_counts),
        "bullet_lines": _summary(bullet_counts),
        "speech_count": _summary(speech_counts),
        "code_block_rate": _rate(code_block_counts, count),
        "settings": {
            "tone_threshold": threshold,
            "min_len": min_len,
            "exclude_quote": exclude_quote,
            "exclude_code": exclude_code,
        },
        "rules": {
            "kind": "toc and h2>=4 => periodic; speech headings>=2 => periodic; no toc and h2<=3 => event",
        },
    }
    return stats


def _remove_noise_lines(text: str) -> str:
    lines = text.splitlines()
    cleaned: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            cleaned.append(line)
            continue
        if stripped == "すべて表示":
            continue
        if "http://" in stripped or "https://" in stripped or "www." in stripped:
            # likely url card line
            continue
        cleaned.append(line)
    return "\n".join(cleaned)


def _rate(values: list[int], total: int) -> float:
    if total <= 0:
        return 0.0
    return sum(values) / total


def _percentile(values: list[int], p: float) -> float:
    if not values:
        return 0.0
    sorted_vals = sorted(values)
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    if p <= 0:
        return float(sorted_vals[0])
    if p >= 100:
        return float(sorted_vals[-1])
    rank = int(round((p / 100) * (len(sorted_vals) - 1)))
    return float(sorted_vals[rank])


def _summary(values: list[int]) -> dict[str, float]:
    if not values:
        return {"mean": 0.0, "median": 0.0, "p25": 0.0, "p75": 0.0, "p90": 0.0}
    return {
        "mean": float(mean(values)),
        "median": float(median(values)),
        "p25": _percentile(values, 25),
        "p75": _percentile(values, 75),
        "p90": _percentile(values, 90),
    }


def _write_back(
    path: Path,
    frontmatter: dict[str, Any],
    body: str,
    tone: str,
    kind: str,
    analysis_version: str,
    mode: str,
    backup: bool,
) -> None:
    update = dict(frontmatter)
    _set_key(update, "tone", tone, mode)
    _set_key(update, "article_kind", kind, mode)
    _set_key(update, "analysis_version", analysis_version, mode)

    new_frontmatter = dump_frontmatter(update)
    content = "---\n" + new_frontmatter + "---\n" + body

    if backup:
        backup_path = path.with_suffix(path.suffix + ".bak")
        backup_path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")

    path.write_text(content, encoding="utf-8")


def _set_key(data: dict[str, Any], key: str, value: str, mode: str) -> None:
    if mode == "keep" and key in data:
        return
    data[key] = value
