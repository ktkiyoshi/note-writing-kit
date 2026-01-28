from diary_summary.cli import _summarize
from diary_summary.models import DiaryPage
from diary_summary.summarizer import ManualSummarizer


def test_tag_aggregation_allows_duplicates():
    pages = [
        DiaryPage(
            page_id="1",
            date="2026-01-01",
            title="A",
            tags=["Work", "Life"],
            text="alpha",
            daily_summary="",
        ),
        DiaryPage(
            page_id="2",
            date="2026-01-02",
            title="B",
            tags=["Work"],
            text="beta",
            daily_summary="",
        ),
    ]

    summarizer = ManualSummarizer()
    daily, tags = _summarize(summarizer, pages)

    assert len(daily) == 2
    tag_map = {tag.tag: tag.summary for tag in tags}
    assert "Work" in tag_map
    assert "Life" in tag_map
