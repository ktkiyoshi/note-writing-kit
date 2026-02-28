# Notion 日記要約抽出ツール 設計書

## 1. 目的とスコープ
- Notionデータベースの日記を期間指定で抽出し、本文と要約をMarkdownでローカル保存する。
- 本設計はローカル実行のPython CLIを想定し、Notionへの書き戻しやWeb UIは対象外とする。

## 2. システム構成
- 実行形態: ローカルCLI
- 主要モジュール:
  - config: 環境変数/.envの読み込み
  - notion_client: Notion APIアクセス
  - block_parser: ブロック取得と再帰処理
  - text_renderer: Markdown互換テキスト生成
  - summarizer: 要約処理のインターフェース
  - formatter: 出力Markdownの組み立て
  - cli: 引数解析と実行制御

## 3. データモデル
- DiaryPage
  - id: str
  - date: str (YYYY-MM-DD)
  - title: str
  - tags: list[str]
  - text: str
  - daily_summary: str
- Block
  - id: str
  - type: str
  - text: str
  - children: list[Block]
- DailySummary
  - date: str
  - title: str
  - tags: list[str]
  - summary: str
  - body: str
- OverallSummary
  - highlights: str
  - trends: str
  - actions: str

## 4. 処理フロー
1. CLI引数で開始日・終了日・出力先・Tagフィルタを受け取る。
2. configで`NOTION_TOKEN`と`NOTION_DATABASE_ID`を取得する。
3. Notion DBに対して期間フィルタと日付昇順ソートでページ一覧を取得する（Tag指定時はOR条件を追加）。
4. 各ページのブロックをNotion Blocks APIで取得し、子ブロックは再帰的に取得する。
5. ブロックをMarkdown互換のプレーンテキストへ変換する。
6. summarizerで日別要約（Map）を生成する（manual/openaiを切替）。
7. 日別要約を集約し、期間全体要約（Reduce）を生成する。
8. formatterで所定のMarkdown構造に整形し、ファイル保存する。

## 5. Notion API設計
### 5.1 ページ取得
- エンドポイント: `POST /v1/databases/{database_id}/query`
- フィルタ:
  - Date >= start_date
  - Date <= end_date
  - Tag指定時は `Tag contains <tag>` のOR条件を追加
- ソート: Date 昇順

### 5.2 ブロック取得
- エンドポイント: `GET /v1/blocks/{block_id}/children`
- ページネーション対応
- 子ブロックがある場合は再帰取得

### 5.3 ブロック種別と変換方針
- paragraph: そのまま行として出力
- heading_1: `# `
- heading_2: `## `
- heading_3: `### `
- bulleted_list_item: `- `
- numbered_list_item: `1. `
- to_do: `- [ ] ` / `- [x] `
- toggle: `> ` を付与して行出力、子要素はインデント
- quote: `> `
- code: 
  - ```
  - 言語指定がある場合は ```lang
  - ブロック末尾で ```
- 画像/埋め込み/ファイル等: 無視

## 6. 要約処理インターフェース
- 目的: 要約手段（OpenAI/手動/ローカルLLM）を差し替え可能にする。

### 6.1 インターフェース例
- `summarize_daily(text, meta) -> str`
- `summarize_overall(daily_summaries) -> OverallSummary`
- `summarize_by_tag(tag, daily_summaries) -> str`

### 6.2 参考実装方針
- manual: 日別要約を空文字で返し、後で手作業入力可能にする
- openai: APIで日別/全体を生成（Tag別要約は現在出力に含めない）
- local_llm: ローカル推論に差し替え

## 7. 出力仕様
- ファイル名: `summary_YYYY-MM-DD_to_YYYY-MM-DD.md`
- Markdown構造:
  - Overall（期間/Tag/件数）
  - Daily Notes (compressed)
- Titleが空の場合は`(no title)`を使用
- Bodyは本文を行単位で出力する

## 8. 例外・エラーハンドリング
- APIエラー時はリトライ（例: 429/5xx）
- ページ取得ゼロ件の場合は空のテンプレートを出力
- タイトル欠落時は`(no title)`
- Tag未設定の場合は空配列

## 9. 設定とCLI
- 環境変数/.env:
  - `NOTION_TOKEN`
  - `NOTION_DATABASE_ID`
  - `SUMMARY_API_KEY`（任意）
- CLI例:
  - `python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./out_diaries`
  - `python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./out_diaries --tags 仕事,旅行`

## 10. テスト方針（最小）
- ブロック変換のユニットテスト
- Tag別集約ロジックのテスト
- 空データ/タイトル欠落時の出力テスト
