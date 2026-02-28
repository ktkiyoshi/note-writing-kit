# notion-toolbox

Notionのデータベースを対象にしたローカルCLIツール集です。現在は2つの機能を提供します。

## Tools
- `diary_summary`: 日記DBを期間指定で抽出し、要約Markdownを生成
- `article_corpus`: note記事DBから本文を抽出し、記事コーパスを生成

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
NOTION_DATABASE_ID_ARTICLES=yyyy
# 任意
SUMMARY_API_KEY=yyyy
```

## diary_summary
Notionの日記DBから期間指定で抽出し、Markdownで要約を保存します。

### Usage
```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./out_diaries
```
`--out` を省略した場合は `./out_diaries` が既定です。

Tag指定（OR検索）:
```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./out_diaries --tags 仕事,旅行
```

### Output
`out_diaries/summary_YYYY-MM-DD_to_YYYY-MM-DD.md`（既定）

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

### Summarizer
`diary_summary/summarizer.py` の `Summarizer` を実装して差し替え可能です。

OpenAIを使う場合:
```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./out_diaries --summarizer openai
```
`SUMMARY_API_KEY` が必要です。

## article_corpus
Notionのnote記事DBから本文をMarkdownで抽出し、1記事=1ファイルで保存します。

### Usage
```bash
python -m article_corpus --start 2026-01-01 --end 2026-03-31 --types 育児 --out ./out_articles
```
`--out` を省略した場合は `./out_articles` が既定です。

既存ファイルをスキップ:
```bash
python -m article_corpus --start 2026-01-01 --end 2026-03-31 --types 育児 --out ./out_articles --skip-existing
```

index.jsonl をこの実行分だけで再生成する場合:
```bash
python -m article_corpus --start 2026-01-01 --end 2026-03-31 --types 育児 --out ./out_articles --rebuild-index
```

### Output
```text
out_articles/
  articles/
    YYYY-MM-DD_<slugified_title>.md
  index.jsonl
```

記事ファイルの先頭にYAMLメタデータが付きます。

## Notes
- Titleが空の場合は `(no title)`
- Tagが未設定の場合は空配列
- Notion APIのレート制限を考慮し、簡易的なスリープを挿入
