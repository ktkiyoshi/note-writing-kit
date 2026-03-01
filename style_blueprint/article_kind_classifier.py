from __future__ import annotations


def guess_kind(features: dict[str, int | bool]) -> tuple[str, str]:
    toc = bool(features.get("toc"))
    h2 = int(features.get("h2", 0))
    speech_heading_count = int(features.get("speech_heading_count", 0))

    if toc and h2 >= 4:
        return "periodic", "toc_and_h2>=4"
    if speech_heading_count >= 2:
        return "periodic", "speech_headings>=2"
    if not toc and h2 <= 3:
        return "event", "no_toc_and_h2<=3"
    return "unknown", "rule_not_matched"
