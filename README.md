# notion-toolbox

Notionのデータベースを対象にしたローカルCLIツール集です。現在は3つの機能を提供します。

## Tools
- `diary_summary`: 日記DBを期間指定で抽出し、要約Markdownを生成
- `article_corpus`: note記事DBから本文を抽出し、記事コーパスを生成
- `style_blueprint`: 記事コーパスを解析し、article_report/style_profile を生成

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
# 任意（diary_summaryのopenaiモードのみ）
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

## style_blueprint (phase2)
記事コーパスを解析して、`article_report` と `style_profile` を生成します。

### Usage
```bash
python -m style_blueprint --in ./out_articles/articles --out ./out_articles/style
```

主な出力:
- `article_report.csv`
- `article_report.jsonl`
- `style_profile.json`

`--write-back` を付けるとYAMLに `tone` と `article_kind` を追記します。

## Notes
- Titleが空の場合は `(no title)`
- Tagが未設定の場合は空配列
- Notion APIのレート制限を考慮し、簡易的なスリープを挿入


## Workflow: Diary -> note draft (Phase 4) (APIキーなし / ChatGPTで記事ドラフト生成)

Phase 4 は「指定期間の日記」から note 用の記事ドラフト（骨格〜本文）を作る工程です。  
**OpenAI API は使いません（APIキー不要）**。Project の情報源（Files）にある最終版ガイドを前提に、ChatGPT でドラフト生成します。

### 前提（Projectの情報源 / Files）
Phase 2 の成果として、Project の情報源に以下が入っている前提です。

- `style_guide_final.md`
- `blueprints_final.md`
- `do_dont_final.md`

（任意）
- `all_articles.md`（過去記事参照を強めたい場合）
- `article_report.csv` / `style_profile.json`（スタイル更新の材料）

---

### 初回（フェーズ4の起動）
1) Notionの日記DBから、対象期間の日記を抽出（ツール）
```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./out_diaries
```

2) ChatGPT（Project内チャット）に、抽出した日記Markdownを添付してドラフト生成（手動）
- 添付：`./out_diaries` の生成物（期間の日記まとめmd）
- 参照：Project の情報源（上記 final 3ファイル）

#### ChatGPTプロンプト例（フェーズ4：初回/通常）
```text
目的：添付の日記（指定期間）をもとに、note用の記事ドラフトを作ってください。
前提：Projectの情報源にある
- style_guide_final.md
- blueprints_final.md
- do_dont_final.md
を必ず守ってください。

方針：
- 地の文は必ず「です・ます」で統一。
- 過去記事の文章をコピーせず、出来事は日記から、構成と書き方はBlueprintから。
- 説明しすぎず、セリフや具体描写で読ませる。

依頼：
1) まず、この期間が「イベント型」か「定期振り返り型」かを判断し、採用したBlueprint名を1行で宣言してください。
2) つづいて、note記事のドラフト本文を作ってください。
   - 冒頭：今回のテーマ（または主題）を提示
   - 目次（必要なら）
   - 本文：章立てで展開
   - 結び：余韻のある締め
3) 最後に「このドラフトに入れた出来事の出典（日記のどの部分か）」を箇条書きで簡単にメモしてください（公開しない前提の制作メモ）。

出力：
- 「記事本文（Markdown）」を完成形でください。
- 制作メモは本文の後ろに区切って付けてください。
```

---

### 更新時（毎回のルーチン）
1) 記事化したい期間を決める（手動）

2) `diary_summary` で日記を抽出（ツール）
```bash
python -m diary_summary --start YYYY-MM-DD --end YYYY-MM-DD --out ./out_diaries
```

3) ChatGPTに日記Markdownを添付してドラフト生成（手動）

4) 必要に応じて、同じチャットで追記・修正依頼（手動）
- 例：「この段落を短く」「見出しを増やす」「エピソード順を入れ替える」など

---

## (Deferred) Phase 3: Retrieval / RAG (後回し)

Phase 3 は、過去記事をチャンク化して検索（BM25/ベクトル）し、Phase 4 のドラフト生成時に **似た過去記事の“型”や“論点”を自動参照**するための工程です。  
現時点では **運用コストに対する効果が読めるまで後回し**にし、Phase 4 は下記の運用で進めます。

- 参照（過去記事）は基本「手動」：必要なら `all_articles.md` をChatGPTに添付して強める
- 本格的な自動検索（RAG）は、必要性が出たタイミングで導入する


