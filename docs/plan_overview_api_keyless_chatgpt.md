# 計画書：note記事コーパスの整備とスタイル確立（APIキーなし／ChatGPT活用）

本書は、README.md（`diary_summary` / `article_corpus` / `style_blueprint`）の実行方法に合わせて、今回の運用計画を **手動／ツール／ChatGPT** に分解し、各ステップの **入力（In）／出力（Out）**、および **初回実行／更新時** の手順を整理したものです。

---

## 0. 前提・方針

- OpenAI APIは使用しない（APIキー不要）
- ツールは **材料生成（CSV/JSON）まで** に集中し、文章化された最終ガイド／テンプレは **ChatGPTで作成・更新**する
- Notion側は「1ページ=1記事」で全文を保存しておく（本文はページ本文に記載）

---

## 1. 生成物（成果物）一覧

### 1.1 ツールが生成・更新する成果物
- `out_articles/articles/*.md`（1記事=1md、YAML付き）
- `out_articles/index.jsonl`（記事一覧）
- `out_articles/style/article_report.csv`（記事ごとの解析レポート：最重要）
- `out_articles/style/article_report.jsonl`（同上のJSONL）
- `out_articles/style/style_profile.json`（集計・解析設定）

### 1.2 ChatGPTが生成・更新する成果物（最終版）
- `style_guide_final.md`（あなた専用の文体・構成ガイド。今後は「です・ます」固定を明文化）
- `blueprints_final.md`（イベント型／定期振り返り型テンプレ）
- （任意）`do_dont_final.md`（混在防止、ノイズ除外、運用メモ）

---

## 2. 環境設定（手動・初回のみ）

### 2.1 `.env` / 環境変数
READMEの前提に従い設定する。

```env
NOTION_TOKEN=secret_xxx
NOTION_DATABASE_ID=xxxx              # diary_summary 用（日記DB）
NOTION_DATABASE_ID_ARTICLES=yyyy     # article_corpus 用（記事DB）
# SUMMARY_API_KEY は今回は使用しない（APIキーなし方針）
```

---

## 3. 初回実行手順（“土台づくり”）

### Step 1（手動）：note投稿 → Notionへ全文保存
**やること**
- noteに記事を投稿（過去分含めてNotionに揃っている状態にする）
- Notionの記事DBに「1ページ=1記事」で本文を保存し、`publish_date / types / url` を入力する

**In**
- note本文／URL

**Out**
- Notion記事DBに記事が揃う

---

### Step 2（ツール）：Notion記事DB → ローカル記事コーパス生成（フェーズ1）
`article_corpus` を実行し、記事を `out_articles/articles` に出力する。

**コマンド例（期間＋Type指定）**
```bash
python -m article_corpus --start 2026-01-01 --end 2026-03-31 --types 育児 --out ./out_articles
```

**In**
- Notion記事DB（`NOTION_DATABASE_ID_ARTICLES`）

**Out**
- `out_articles/articles/*.md`
- `out_articles/index.jsonl`

---

### Step 3（ツール）：記事md → “材料”生成（フェーズ2）
`style_blueprint` を実行し、記事ごとの解析レポートと集計を出力する。

**コマンド例**
```bash
python -m style_blueprint --in ./out_articles/articles --out ./out_articles/style
```

（任意）各記事mdのYAMLに `tone` / `article_kind` を追記したい場合：
```bash
python -m style_blueprint --in ./out_articles/articles --out ./out_articles/style --write-back
```

**In**
- `out_articles/articles/*.md`

**Out**
- `out_articles/style/article_report.csv`
- `out_articles/style/article_report.jsonl`
- `out_articles/style/style_profile.json`

---

### Step 4（ChatGPT）：最終版ガイド・テンプレ作成（初回）
**ChatGPTに渡すIn（推奨）**
- `all_articles.md`（全記事結合）
- `out_articles/style/article_report.csv`
- `out_articles/style/style_profile.json`

**ChatGPTでやること**
- `style_guide_final.md`（文体・構成ルール。今後は「です・ます固定」）
- `blueprints_final.md`（イベント型／定期振り返り型テンプレをあなた専用に確定）
- （任意）`do_dont_final.md`

**Out**
- 上記の最終版ファイル（ローカルに保存）

---

## 4. 更新時のルーチン（新記事追加ごと）

### Step 1（手動）：新note投稿 → Notionへ全文保存
初回と同様に、Notionの記事DBへ保存する。

---

### Step 2（ツール）：記事コーパス更新（フェーズ1）
基本は増分運用（既存mdはスキップ）を推奨。

**コマンド例（既存をスキップ）**
```bash
python -m article_corpus --start 2026-01-01 --end 2026-03-31 --types 育児 --out ./out_articles --skip-existing
```

（任意）indexを作り直したい場合：
```bash
python -m article_corpus --start 2026-01-01 --end 2026-03-31 --types 育児 --out ./out_articles --rebuild-index
```

**In**
- Notion記事DB

**Out**
- `out_articles/articles/*.md`（新規が追加／必要に応じて更新）
- `out_articles/index.jsonl`（必要に応じて再生成）

---

### Step 3（ツール）：材料を再生成（フェーズ2）
```bash
python -m style_blueprint --in ./out_articles/articles --out ./out_articles/style
```

**In**
- `out_articles/articles/*.md`

**Out**
- `out_articles/style/article_report.csv/jsonl`
- `out_articles/style/style_profile.json`

---

### Step 4（ChatGPT）：最終版ガイドの差分更新
**ChatGPTに渡すIn（更新時）**
- 新記事md（1本）
- 更新後 `article_report.csv`
- 更新後 `style_profile.json`
- 既存の `style_guide_final.md` / `blueprints_final.md`（更新対象として渡す）

**Out**
- 更新された `style_guide_final.md`
- 更新された `blueprints_final.md`

---

## 5. 参考：日記→記事ドラフト生成へ進む場合（次フェーズ）
本計画（スタイル確立）の次に、日記を材料に記事ドラフトを生成する場合は `diary_summary` を利用する。

**コマンド例**
```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./out_diaries
```

日記Markdownと `style_guide_final.md / blueprints_final.md` をChatGPTに渡し、記事ドラフトを作成する。

---

## 6. 役割分担まとめ（要点）
- **手動**：note投稿／Notionへ全文保存（正本を作る）
- **ツール**：
  - `article_corpus`：Notion記事DB → `out_articles/articles/*.md`
  - `style_blueprint`：md → `article_report` ＋ `style_profile`（材料）
  - `diary_summary`（次フェーズ）：Notion日記DB → 日記Markdown
- **ChatGPT**：材料（全記事＋レポート）から最終版ガイド・テンプレを作り、更新時は差分反映する
