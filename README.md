# notion-toolbox

Notionのデータベースを対象にしたローカルCLIツール集です。現在は3つの機能を提供します。

文章化された最終ガイド／テンプレは ChatGPT で作成・更新する方針です（OpenAI APIキー不要）。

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


## Workflow: Style guide & blueprints update (Phase 2) (APIキーなし / ChatGPTを編集者として使う)

このリポジトリの `article_corpus` と `style_blueprint` は **材料（コーパスと分析レポート）を作る**ところまで担当し、
最終版のガイド文章（`style_guide_final.md` / `blueprints_final.md` / `do_dont_final.md`）は **ChatGPT（Project内）で作成・更新**します。
OpenAI APIキーは不要です。

### 初回（v1確定）
1) Notionに記事を揃える（1ページ=1記事、本文はページ本文、`publish_date/types/url` を入力）

2) 記事コーパス生成（phase1）
```bash
python -m article_corpus --start 2026-01-01 --end 2026-12-31 --types 育児 --out ./out_articles
```

3) 材料生成（phase2）
```bash
python -m style_blueprint --in ./out_articles/articles --out ./out_articles/style
```

4) ChatGPTへ渡すために全記事を結合（任意だが推奨）
```bash
for f in ./out_articles/articles/*.md; do
  echo -e "\n\n<!-- ARTICLE_FILE: $(basename "$f") -->\n"
  cat "$f"
done > all_articles.md
```

5) ChatGPT（Project内）に以下を **情報源（Files）** として追加する
- `all_articles.md`
- `out_articles/style/article_report.csv`
- `out_articles/style/style_profile.json`

6) ChatGPTで最終版を作成（下の「ChatGPTプロンプト例（初回）」を参照）
- 出力された `style_guide_final.md` / `blueprints_final.md` / `do_dont_final.md` をProjectの情報源に追加（以後の更新で差し替え）

### 更新時（新記事追加ごと）
1) note投稿 → Notionの記事DBへ全文保存（手動）

2) 記事コーパス更新（既存スキップ推奨）
```bash
python -m article_corpus --start 2026-01-01 --end 2026-12-31 --types 育児 --out ./out_articles --skip-existing
```

3) 材料を再生成
```bash
python -m style_blueprint --in ./out_articles/articles --out ./out_articles/style
```

4) ChatGPT Projectの情報源を最新版に差し替え
- `article_report.csv`
- `style_profile.json`
- （必要なら）`all_articles.md`

5) ChatGPTで final 3ファイルを差分更新（下の「ChatGPTプロンプト例（更新時）」参照）

6) 更新後の `style_guide_final.md` / `blueprints_final.md` / `do_dont_final.md` をProjectの情報源で最新版に差し替え

---

### ChatGPTプロンプト例（Project内のチャットに貼り付け）

### 初回（v1作成）
```text
Projectの情報源にある最新の
- article_report.csv
- style_profile.json
- all_articles.md
を前提に、今後の記事作成のための最終成果物を作ってください。

方針：
- 地の文は必ず「です・ます」の丁寧口調で統一します（だ・であるは使いません）。
- 会話のセリフ（「」内）は口語のままでOKです。

依頼：
1) style_guide_final.md を作ってください（あなた専用の文体・構成ガイド）。
2) blueprints_final.md を作ってください（イベント型／定期振り返り型の2種類）。
3) 任意で do_dont_final.md を作ってください（混在防止、ノイズ除外、運用メモ）。

出力は、それぞれ「そのままファイル保存できるMarkdown全文」でください。
```

- 初回（v1作成）は README に記載のプロンプトを使用
- 更新時は `docs/chatgpt/ガイド更新用指示プロンプト.md` を使用
  - 変更点サマリ（diff要約）として `change_summary.md` を生成する


## Notes
- Titleが空の場合は `(no title)`
- Tagが未設定の場合は空配列
- Notion APIのレート制限を考慮し、簡易的なスリープを挿入


## Workflow: Diary -> note draft (Phase 4) (APIキーなし / ChatGPTで記事ドラフト生成)

Phase 4 は「指定期間の日記」から note 用の記事ドラフト（骨格〜本文）を作る工程です。  
**OpenAI API は使いません（APIキー不要）**。Project の情報源（Files）にある最終版ガイドを前提に、ChatGPT でドラフト生成します。

### 前提（Projectの情報源 / Files）
Project の情報源に以下が入っている前提です（詳細は Phase 2 を参照）。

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
目的：添付の日記（指定期間）からnote記事ドラフト（Markdown）を作成してください。

必須遵守：Project情報源の style_guide_final.md / blueprints_final.md / do_dont_final.md

要件：
1) この期間がイベント型(A)か定期振り返り(B/B2)か判断し、「採用Blueprint：A/B/B2（理由一言）」を1行で宣言。
2) Blueprintに従って本文をMarkdownで生成（冒頭に対象期間＋テーマ、必要なら目次、章立て、余韻のある締め）。
3) 本文の後ろに区切って「制作メモ（非公開）」として出典（日付＋キーワード/タグ）を箇条書きで付ける。

出力：記事本文（Markdown）＋制作メモのみ。余計な解説は不要。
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


## (Deferred) Phase 3: Retrieval / RAG (後回し)

Phase 3 は、過去記事をチャンク化して検索（BM25/ベクトル）し、Phase 4 のドラフト生成時に **似た過去記事の“型”や“論点”を自動参照**するための工程です。  
現時点では **運用コストに対する効果が読めるまで後回し**にし、Phase 4 は下記の運用で進めます。

- 参照（過去記事）は基本「手動」：必要なら `all_articles.md` をChatGPTに添付して強める
- 本格的な自動検索（RAG）は、必要性が出たタイミングで導入する


