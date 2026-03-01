from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import ast


@dataclass
class MarkdownDocument:
    frontmatter: dict[str, Any]
    body: str
    warnings: list[str]


def load_markdown(path: Path) -> MarkdownDocument:
    text = path.read_text(encoding="utf-8")
    warnings: list[str] = []
    frontmatter: dict[str, Any] = {}
    body = text

    if text.startswith("---"):
        parts = text.split("\n")
        end_index = None
        for i in range(1, len(parts)):
            if parts[i].strip() == "---":
                end_index = i
                break
        if end_index is not None:
            fm_lines = parts[1:end_index]
            body = "\n".join(parts[end_index + 1 :]).lstrip("\n")
            frontmatter, fm_warnings = _parse_frontmatter(fm_lines)
            warnings.extend(fm_warnings)
        else:
            warnings.append("frontmatter_end_not_found")

    return MarkdownDocument(frontmatter=frontmatter, body=body, warnings=warnings)


def dump_frontmatter(frontmatter: dict[str, Any]) -> str:
    try:
        import yaml  # type: ignore

        return yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False).strip() + "\n"
    except Exception:
        return _dump_frontmatter_simple(frontmatter)


def _parse_frontmatter(lines: list[str]) -> tuple[dict[str, Any], list[str]]:
    try:
        import yaml  # type: ignore

        data = yaml.safe_load("\n".join(lines))
        if isinstance(data, dict):
            return data, []
        return {}, ["frontmatter_not_dict"]
    except Exception:
        return _parse_frontmatter_simple(lines)


def _parse_frontmatter_simple(lines: list[str]) -> tuple[dict[str, Any], list[str]]:
    data: dict[str, Any] = {}
    warnings: list[str] = []
    for line in lines:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        raw = value.strip()
        if not key:
            continue
        if raw.startswith("[") and raw.endswith("]"):
            try:
                data[key] = ast.literal_eval(raw)
            except Exception:
                data[key] = raw
                warnings.append(f"frontmatter_value_parse_failed:{key}")
        elif raw.startswith("\"") and raw.endswith("\""):
            data[key] = raw.strip("\"")
        elif raw.startswith("'") and raw.endswith("'"):
            data[key] = raw.strip("'")
        else:
            data[key] = raw
    return data, warnings


def _dump_frontmatter_simple(frontmatter: dict[str, Any]) -> str:
    lines: list[str] = []
    for key, value in frontmatter.items():
        if isinstance(value, list):
            items = ", ".join(_format_value(item) for item in value)
            lines.append(f"{key}: [{items}]")
        else:
            lines.append(f"{key}: {_format_value(value)}")
    return "\n".join(lines) + "\n"


def _format_value(value: Any) -> str:
    if value is None:
        return '""'
    if isinstance(value, str):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return str(value)
