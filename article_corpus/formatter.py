from __future__ import annotations

import unicodedata

from .models import ArticlePage


def slugify_title(title: str, max_length: int = 80) -> str:
    raw = title.strip()
    if not raw or raw == "(no title)":
        return "no-title"

    result: list[str] = []
    for ch in raw:
        if ch.isspace():
            if result and result[-1] != "-":
                result.append("-")
            continue
        if ch.isascii():
            if ch.isalnum():
                result.append(ch.lower())
            continue
        category = unicodedata.category(ch)
        if category.startswith("L") or category.startswith("N"):
            result.append(ch)

    slug = "".join(result).strip("-")
    if not slug:
        return "no-title"
    if len(slug) > max_length:
        slug = slug[:max_length].strip("-")
    return slug or "no-title"


def format_article(page: ArticlePage) -> str:
    lines: list[str] = ["---"]
    lines.append(f'title: "{_yaml_escape(page.title)}"')
    lines.append(f'publish_date: "{page.publish_date}"')
    if page.publish_date_source:
        lines.append(f'publish_date_source: "{page.publish_date_source}"')
    types_value = ", ".join(f'"{_yaml_escape(item)}"' for item in page.types)
    lines.append(f"types: [{types_value}]")
    if page.url:
        lines.append(f'url: "{_yaml_escape(page.url)}"')
    else:
        lines.append('url: ""')
    lines.append(f'notion_page_id: "{page.page_id}"')
    lines.append('source: "notion"')
    lines.append("---")
    lines.append("")
    lines.append(page.text)
    return "\n".join(lines).rstrip() + "\n"


def _yaml_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')
