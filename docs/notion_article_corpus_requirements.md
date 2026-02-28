# Notion note記事コーパス抽出ツール 要件定義書（追補／Codex実装依頼用）

## 1. 目的（Purpose）
Notionのデータベースに保存されている **過去のnote記事（全文）** を対象に、指定条件で抽出し、**ローカルへ Markdown 形式で1記事=1ファイルとして保存**するツールを開発する。

- 主目的：過去記事を「参照できる素材（コーパス）」として整備し、今後の執筆（ドラフト生成）に活用する  
- 副目的：TypeやPublish dateなどのメタ情報を保持し、後続の検索・分類・RAGに使える形にする  

---

## 2. 対象データ（Notion 側仕様）

### 2.1 データ構造
- 記事は Notionの **データベース** として管理
- **1ページ = 1記事**
- 本文は **ページ本文（Blocks）** に書かれている（プロパティではない）

### 2.2 必須プロパティ（最低限）
| プロパティ名 | 型 | 備考 |
|---|---|---|
| Title | Title | 記事タイトル |
| Publish date | Date | note公開日相当。なければ作成日時等で代替可 |
| Type | Select or Multi-select | 例：育児 |
| URL | URL | note記事URL（任意だがあると良い） |

- プロパティ名は原則固定（既存運用に合わせる）
- `Publish date` が空の場合も想定（後述のフォールバック）

---

## 3. 機能要件

### 3.1 記事の抽出（条件指定）
以下条件でDBからページ一覧を取得できること。

- 期間指定（任意）
  - `Publish date >= start_date`
  - `Publish date <= end_date`
- Type指定（任意）
  - 複数指定は **OR条件**
- 取得結果は `Publish date` 昇順（同日なら作成日時昇順）でソート

> 補足：既存の日記ツールと同様に「期間指定が変わるだけで月次・週次」ができる構造にする。

### 3.2 本文の取得（Notion Blocks API）
- 対象ページについて Blocks API で本文ブロックを取得
- 子ブロック（toggle等）は **再帰的に取得**
- ページネーション対応

#### 対応ブロック種別（最低限）
日記ツールと同じでOK：
- paragraph
- heading_1 / heading_2 / heading_3
- bulleted_list_item
- numbered_list_item
- to_do
- toggle
- quote
- code

画像・埋め込み・ファイル等は無視してよい。

### 3.3 Markdown変換と保存
- 本文ブロックを Markdown互換テキストへ変換
- 1記事=1ファイルで保存
- ファイル先頭に **YAMLメタデータ**を付与する（後続処理のため）

#### 出力ディレクトリ構造（固定）
```text
out_articles/
  articles/
    YYYY-MM-DD_<slugified_title>.md
  index.jsonl   (任意だが推奨)
```

#### 1記事ファイルのフォーマット（固定）
```md
---
title: "..."
publish_date: "YYYY-MM-DD"
types: ["育児"]
url: "https://note.com/..."
notion_page_id: "..."
source: "notion"
---

本文（Markdown）
```

- `publish_date` が空の場合：
  - `created_time` を `publish_date` と同等に扱い、`publish_date` に採用する
  - 由来が分かるよう `publish_date_source: created_time` を付与する
- titleが空の場合は `(no title)` を使用
- Notionの `Type` プロパティは、出力では `types` 配列として保持する
- `publish_date_source` は、`publish_date` が `created_time` 由来の場合に必須で付与する

#### slugified_title ルール
- 空白・連続空白は `-` に統一
- 記号は削除
- 英数字は小文字化
- 全角はそのまま
- 最大長は 80 文字
- タイトル空の場合は `no-title`
- 結果が空なら `no-title`

### 3.4 index.jsonl 出力（推奨）
各記事1行のJSONを出力する（検索・集計用）。

例：
```json
{"path":"articles/2026-01-27_xxx.md","title":"...","publish_date":"2026-01-27","types":["育児"],"url":"...","notion_page_id":"..."}
```

---

## 4. 非機能要件

### 4.1 実行環境
- Python 3.x
- ローカルCLI実行

### 4.2 設定方法
環境変数または `.env` で設定：
- `NOTION_TOKEN`
- `NOTION_DATABASE_ID_ARTICLES`

（既存の日記ツールと併用する前提なので、DB IDは分ける）

### 4.3 安定性・負荷
- API 429/5xx はリトライ（指数バックオフ）
- Blocks取得はページネーションを確実に処理
- 途中失敗時の再実行を考慮（既存ファイルがあればスキップするオプションがあると良い）
- index.jsonl を再生成するためのオプション（例: `--rebuild-index`）があると良い

---

## 5. 実装スコープ外（今回は不要）
- Notionへの書き戻し
- noteサイトのスクレイピング
- ベクトルDB構築やEmbedding生成（後続フェーズ）

---

## 6. 完成条件（Definition of Done）
- 指定条件で記事が取得され、本文が破綻なくMarkdown化される
- 1記事=1ファイルとして保存され、YAMLメタが付与される
- index.jsonl が生成される（推奨要件）
- 0件でも空indexなどが生成され、CLIが正常終了する
