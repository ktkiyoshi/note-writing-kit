from __future__ import annotations

from collections import Counter


def extract_phrases(text: str, min_len: int = 4, max_len: int = 12, min_count: int = 2) -> list[tuple[str, int]]:
    sentences = _split_sentences(text)
    counter: Counter[str] = Counter()
    for sentence in sentences:
        s = sentence.strip()
        if min_len <= len(s) <= max_len:
            counter[s] += 1
    return [(phrase, count) for phrase, count in counter.most_common(10) if count >= min_count]


def _split_sentences(text: str) -> list[str]:
    parts: list[str] = []
    buff: list[str] = []
    for ch in text:
        buff.append(ch)
        if ch in "。！？\n":
            parts.append("".join(buff))
            buff = []
    if buff:
        parts.append("".join(buff))
    return parts
