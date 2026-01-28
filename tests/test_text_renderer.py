from diary_summary.text_renderer import render_blocks


def test_render_blocks_basic():
    blocks = [
        {"type": "heading_1", "heading_1": {"rich_text": [{"plain_text": "Title"}]}},
        {"type": "paragraph", "paragraph": {"rich_text": [{"plain_text": "Hello"}]}},
        {"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"plain_text": "Item"}]}},
        {"type": "to_do", "to_do": {"rich_text": [{"plain_text": "Task"}], "checked": True}},
        {
            "type": "toggle",
            "toggle": {"rich_text": [{"plain_text": "More"}]},
            "children": [
                {"type": "paragraph", "paragraph": {"rich_text": [{"plain_text": "Child"}]}},
            ],
        },
        {"type": "code", "code": {"rich_text": [{"plain_text": "print('x')"}], "language": "python"}},
    ]

    rendered = render_blocks(blocks)
    assert "# Title" in rendered
    assert "Hello" in rendered
    assert "- Item" in rendered
    assert "- [x] Task" in rendered
    assert "> More" in rendered
    assert "  Child" in rendered
    assert "```python" in rendered
    assert "print('x')" in rendered
