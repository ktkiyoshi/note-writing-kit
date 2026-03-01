from __future__ import annotations

import re


HEADING_RE = re.compile(r"^(#{1,3})\s+")
H2_SPEECH_RE = re.compile(r"^##\s+「")
BULLET_RE = re.compile(r"^(-\s+|\*\s+|\d+\.\s+)")
TOC_RE = re.compile(r"^#{1,2}\s+目次")


def extract_features(body_text: str) -> dict[str, int | bool]:
    lines, code_block_count = _strip_code_blocks(body_text)

    h1 = h2 = h3 = 0
    quote_lines = 0
    bullet_lines = 0
    toc = False
    speech_heading_count = 0

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith(">"):
            quote_lines += 1
        if BULLET_RE.match(stripped):
            bullet_lines += 1
        heading_match = HEADING_RE.match(stripped)
        if heading_match:
            level = len(heading_match.group(1))
            if level == 1:
                h1 += 1
            elif level == 2:
                h2 += 1
            else:
                h3 += 1
            if TOC_RE.match(stripped):
                toc = True
            if H2_SPEECH_RE.match(stripped):
                speech_heading_count += 1

    length = len(body_text)
    paragraphs = _count_paragraphs(body_text)
    speech_count = body_text.count("「") + body_text.count("」")

    return {
        "toc": toc,
        "h1": h1,
        "h2": h2,
        "h3": h3,
        "quote_lines": quote_lines,
        "bullet_lines": bullet_lines,
        "code_blocks": code_block_count,
        "length": length,
        "paragraphs": paragraphs,
        "speech_count": speech_count,
        "speech_heading_count": speech_heading_count,
    }


def _strip_code_blocks(text: str) -> tuple[list[str], int]:
    lines = text.splitlines()
    filtered: list[str] = []
    in_code = False
    code_blocks = 0
    for line in lines:
        if line.strip().startswith("```"):
            in_code = not in_code
            if not in_code:
                code_blocks += 1
            continue
        if in_code:
            continue
        filtered.append(line)
    return filtered, code_blocks


def _count_paragraphs(text: str) -> int:
    blocks = [block for block in re.split(r"\n\s*\n", text) if block.strip()]
    return len(blocks)
