from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


POLITE_TOKENS = ["です", "ます", "でした", "ません", "でしょう", "でした。", "ます。"]
PLAIN_TOKENS = ["だ", "である", "だった", "であった"]


@dataclass
class ToneResult:
    tone: str
    polite_score: int
    plain_score: int
    details: dict[str, int]


def classify(
    body_text: str,
    *,
    exclude_quote: bool = True,
    exclude_code: bool = True,
    threshold: float = 1.5,
    min_len: int = 200,
) -> ToneResult:
    filtered = _filter_text(body_text, exclude_quote=exclude_quote, exclude_code=exclude_code)
    text_len = len(filtered)
    polite_score = _count_tokens(filtered, POLITE_TOKENS)
    plain_score = _count_tokens(filtered, PLAIN_TOKENS)

    if text_len < min_len or (polite_score == 0 and plain_score == 0):
        tone = "unknown"
    elif polite_score >= plain_score * threshold and polite_score > 0:
        tone = "polite"
    elif plain_score >= polite_score * threshold and plain_score > 0:
        tone = "plain"
    else:
        tone = "mixed"

    return ToneResult(
        tone=tone,
        polite_score=polite_score,
        plain_score=plain_score,
        details={"length": text_len},
    )


def _filter_text(text: str, *, exclude_quote: bool, exclude_code: bool) -> str:
    lines = text.splitlines()
    filtered_lines: list[str] = []
    in_code = False
    for line in lines:
        if exclude_code and line.strip().startswith("```"):
            in_code = not in_code
            continue
        if exclude_code and in_code:
            continue
        if exclude_quote and line.lstrip().startswith(">"):
            continue
        filtered_lines.append(line)
    return "\n".join(filtered_lines)


def _count_tokens(text: str, tokens: Iterable[str]) -> int:
    count = 0
    for token in tokens:
        if not token:
            continue
        count += text.count(token)
    return count
