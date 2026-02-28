from __future__ import annotations

from typing import Any


def render_blocks(blocks: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for block in blocks:
        lines.extend(_render_block(block, indent=0))
    return "\n".join(line for line in lines if line is not None)


def _render_block(block: dict[str, Any], indent: int) -> list[str]:
    block_type = block.get("type")
    renderer = _RENDERERS.get(block_type)
    if renderer is None:
        return []
    return renderer(block, indent)


def _rich_text_to_plain(rich_text: list[dict[str, Any]]) -> str:
    return "".join(piece.get("plain_text", "") for piece in rich_text)


def _render_paragraph(block: dict[str, Any], indent: int) -> list[str]:
    text = _rich_text_to_plain(block["paragraph"].get("rich_text", []))
    return [_indent(text, indent)] if text else []


def _render_heading(block: dict[str, Any], indent: int, level: int) -> list[str]:
    key = f"heading_{level}"
    text = _rich_text_to_plain(block[key].get("rich_text", []))
    return [_indent("#" * level + " " + text, indent)] if text else []


def _render_bulleted(block: dict[str, Any], indent: int) -> list[str]:
    text = _rich_text_to_plain(block["bulleted_list_item"].get("rich_text", []))
    return [_indent("- " + text, indent)] if text else []


def _render_numbered(block: dict[str, Any], indent: int) -> list[str]:
    text = _rich_text_to_plain(block["numbered_list_item"].get("rich_text", []))
    return [_indent("1. " + text, indent)] if text else []


def _render_todo(block: dict[str, Any], indent: int) -> list[str]:
    data = block["to_do"]
    text = _rich_text_to_plain(data.get("rich_text", []))
    checked = data.get("checked")
    box = "- [x] " if checked else "- [ ] "
    return [_indent(box + text, indent)] if text else []


def _render_toggle(block: dict[str, Any], indent: int) -> list[str]:
    data = block["toggle"]
    text = _rich_text_to_plain(data.get("rich_text", []))
    lines: list[str] = []
    if text:
        lines.append(_indent("> " + text, indent))
    for child in block.get("children", []):
        lines.extend(_render_block(child, indent + 2))
    return lines


def _render_quote(block: dict[str, Any], indent: int) -> list[str]:
    text = _rich_text_to_plain(block["quote"].get("rich_text", []))
    return [_indent("> " + text, indent)] if text else []


def _render_code(block: dict[str, Any], indent: int) -> list[str]:
    data = block["code"]
    text = _rich_text_to_plain(data.get("rich_text", []))
    language = data.get("language")
    fence = "```" + (language or "")
    lines = [_indent(fence, indent)]
    if text:
        lines.extend(_indent(line, indent) for line in text.splitlines())
    lines.append(_indent("```", indent))
    return lines


def _indent(text: str, indent: int) -> str:
    return " " * indent + text


_RENDERERS = {
    "paragraph": _render_paragraph,
    "heading_1": lambda block, indent: _render_heading(block, indent, 1),
    "heading_2": lambda block, indent: _render_heading(block, indent, 2),
    "heading_3": lambda block, indent: _render_heading(block, indent, 3),
    "bulleted_list_item": _render_bulleted,
    "numbered_list_item": _render_numbered,
    "to_do": _render_todo,
    "toggle": _render_toggle,
    "quote": _render_quote,
    "code": _render_code,
}
