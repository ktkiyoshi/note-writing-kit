# Notion Diary Summary

Notionデータベースの日記を期間指定で抽出し、Markdownで要約を保存するローカルCLIツールです。

## Features
- 日付範囲でNotionのページを抽出
- ブロックをMarkdown互換テキストへ変換（画像/埋め込みは無視）
- 日別/全体/Tag別の要約（差し替え可能）
- Markdownファイルとしてローカル保存

## Requirements
- Python 3.x
- `requests`

## Setup
1. 依存関係をインストール

```bash
pip install requests
```

2. 環境変数または `.env` を用意

```env
NOTION_TOKEN=secret_xxx
NOTION_DATABASE_ID=xxxx
# 任意
SUMMARY_API_KEY=yyyy
```

## Usage
```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./docs
```

Tag指定（OR検索）:
```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./docs --tags 仕事,旅行
```

### Output
`docs/summary_YYYY-MM-DD_to_YYYY-MM-DD.md`

```md
# Diary Summary (YYYY-MM-DD to YYYY-MM-DD)

## Overall
- 期間: YYYY-MM-DD to YYYY-MM-DD
- Tag: Tag1, Tag2
- 件数: 0

## Daily Notes (compressed)
### YYYY-MM-DD — Title
- Tags: Tag1, Tag2
- Summary:
- Body:
```

## Summarizer
`diary_summary/summarizer.py` の `Summarizer` インターフェースを実装して差し替えできます。

### OpenAI
```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./docs --summarizer openai
```

`SUMMARY_API_KEY` が必要です。

## Notes
- Titleが空の場合は `(no title)`
- Tagが未設定の場合は空配列
- Notion APIのレート制限を考慮し、簡易的なスリープを挿入
