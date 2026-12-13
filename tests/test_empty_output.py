from diary_summary.formatter import format_summary
from diary_summary.models import OverallSummary


def test_empty_output_structure():
    overall = OverallSummary(highlights="", trends="", actions="")
    content = format_summary("2026-01-01", "2026-01-31", overall, [], [], [])

    assert "# Diary Summary (2026-01-01 to 2026-01-31)" in content
    assert "## Overall" in content
    assert "- Tag: (all)" in content
    assert "- 件数: 0" in content
    assert "## Daily Notes (compressed)" in content
