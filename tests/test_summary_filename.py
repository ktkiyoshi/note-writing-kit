from diary_summary.formatter import summary_filename, tag_suffix, write_summary_file


def test_no_tags_is_all():
    assert summary_filename("2026-11-01", "2026-11-30", []) == "summary_2026-11-01_to_2026-11-30_all.md"


def test_tags_keep_order_and_join():
    assert (
        summary_filename("2026-11-01", "2026-11-30", ["育児", "旅行"])
        == "summary_2026-11-01_to_2026-11-30_育児-旅行.md"
    )


def test_duplicate_and_empty_tags_dropped():
    assert tag_suffix(["育児", "", "育児", "旅行"]) == "育児-旅行"


def test_unsafe_chars_replaced():
    assert tag_suffix(["a/b", "c d"]) == "a_b-c_d"


def test_different_tags_do_not_overwrite(tmp_path):
    all_path = write_summary_file(tmp_path, "2026-11-01", "2026-11-30", "all\n", [])
    tagged_path = write_summary_file(tmp_path, "2026-11-01", "2026-11-30", "tagged\n", ["育児", "旅行"])

    assert all_path != tagged_path
    assert all_path.read_text(encoding="utf-8") == "all\n"
    assert tagged_path.read_text(encoding="utf-8") == "tagged\n"
