# Notion note記事コーパス抽出ツール 設計書（追補）

## 1. 目的とスコープ
- Notion記事DBから記事を抽出し、本文をMarkdown化してローカル保存する。
- ローカルCLIを想定。Notionへの書き戻しや検索/RAGは対象外（ただし拡張しやすい構造にする）。

## 2. システム構成（既存資産の流用前提）
既存「日記要約抽出ツール」のモジュール構造を踏襲して再利用する。

- config：環境変数/.env読み込み
- notion_client：Notion APIアクセス（DB query / blocks children）
- block_parser：ブロック取得と再帰処理（ページネーション含む）
- text_renderer：Markdown互換テキスト生成
- formatter：出力Markdown組み立て（YAMLヘッダ付与）
- writer：ファイル保存、index.jsonl更新
- cli：引数解析と実行制御

> summarizer は本ツールでは不要（将来、文体抽出や要約を追加するなら別モジュールで）。

## 3. データモデル
- ArticlePage
  - id: str
  - publish_date: str (YYYY-MM-DD) ※フォールバック込み
  - publish_date_source: str | None（`created_time` 由来の場合のみ）
  - title: str
  - types: list[str]（Notionの `Type` プロパティ由来）
  - url: str | None
  - text: str（Markdown本文）

- Block（既存と同一でOK）
  - id, type, text, children

- ArticleIndexRecord（index.jsonl用）
  - path, title, publish_date, types, url, notion_page_id

## 4. 処理フロー
1. CLI引数で `start/end/type/out/skip_existing` を受け取る
2. configから `NOTION_TOKEN` と `NOTION_DATABASE_ID_ARTICLES` を取得
3. DB query：期間・Typeフィルタ + `Publish date`昇順ソートでページ一覧取得
4. 各ページのBlocksを取得（再帰＆ページネーション）
5. Blocks→Markdown本文へ変換（text_renderer）
6. formatterでYAMLメタ + 本文を組み立て
7. writerで `articles/*.md` 保存、index.jsonlを追記/生成

## 5. Notion API設計

### 5.1 ページ取得（DB query）
- `POST /v1/databases/{database_id}/query`
- フィルタ：
  - Publish date がある場合：`>= start` and `<= end`
  - Type指定がある場合：OR条件
    - Select: `Type equals ...`
    - Multi-select: `Type contains ...`
- ソート：
  - Publish date asc
  - （可能なら）created_time asc

> Publish dateが未設定のページが混在する場合は、取得後にクライアント側で安定ソートしてもよい。
> 本ツールでは `Publish date` が未設定の場合、`created_time` を `publish_date` と同等に扱う。

### 5.2 ブロック取得
- `GET /v1/blocks/{block_id}/children`
- page_size / next_cursor のページネーション対応
- has_children は再帰で取得

## 6. Markdown変換方針（text_renderer）
日記ツールの変換規則をそのまま流用：

- heading_1: `# `
- heading_2: `## `
- heading_3: `### `
- bulleted_list_item: `- `
- numbered_list_item: `1. `
- to_do: `- [ ]` / `- [x]`
- toggle: `> ` + 子要素インデント
- quote: `> `
- code: ```lang ... ```
- 画像/埋め込み/ファイル：無視

## 6.1 slugified_title ルール
- 空白・連続空白は `-` に統一
- 記号は削除
- 英数字は小文字化
- 全角はそのまま
- 最大長は 80 文字
- タイトル空の場合は `no-title`
- 結果が空なら `no-title`

## 7. CLI仕様

### 7.1 コマンド例
- 期間＋Typeで抽出：
  - `python -m article_corpus --start 2026-01-01 --end 2026-03-31 --types 育児 --out ./out_articles`
- Typeのみ：
  - `python -m article_corpus --types 育児 --out ./out_articles`
- 既存ファイルスキップ：
  - `python -m article_corpus --start ... --end ... --out ./out_articles --skip-existing`
- index.jsonl 再生成：
  - `python -m article_corpus --start ... --end ... --out ./out_articles --rebuild-index`

### 7.2 引数
- `--start` (optional) YYYY-MM-DD
- `--end` (optional) YYYY-MM-DD
- `--types` (optional) `,`区切り複数
- `--out` (required) 出力先
- `--skip-existing` (optional) 既存mdがあれば処理スキップ
- `--rebuild-index` (optional) index.jsonl をこの実行分だけで再生成

## 8. エラーハンドリング
- 429/5xx：指数バックオフで数回リトライ
- ページ0件：空のarticles/とindex.jsonlを生成して正常終了
- Title欠落：`(no title)`
- Publish date欠落：created_timeを採用（メタで明示）

## 9. テスト方針（最小）
- block_rendererのユニットテスト（見出し、箇条書き、toggle、code）
- プロパティ欠落時（title/publish/type/url）のフォールバックテスト
- 0件のときの出力テスト
