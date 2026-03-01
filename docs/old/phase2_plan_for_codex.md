# フェーズ2見直し計画書（APIキーなし／ChatGPT活用方針）— Codex実装依頼用

## 1. 背景
現状のフェーズ2出力（`style_profile.json` / `style_guide.md` / `blueprints.md`）は、以下の理由で品質が安定しない。

- 解析ロジックの前処理（改行の潰し込み等）やノイズ（`すべて表示`、URLカード由来の行など）の影響で、統計・抽出結果が薄くなる／不自然になる
- 文章（style_guide/blueprints）までツールが自動生成しようとすると、誤判定・ノイズの影響がそのまま文章に乗り、修正が難しい
- 記事ごとの判定結果が可視化されておらず、どの記事が誤判定か追えない

## 2. 方針（結論）
フェーズ2の役割分担を見直し、**ツールは「正確な材料（数値・一覧・抽出）」を出すことに集中**し、  
**人間向けのStyle Guide／Blueprint（文章化）はChatGPTで行う**。

- OpenAI APIは使用しない（APIキー不要）
- ChatGPTは「手動の編集者」として使う（初回は全記事、以後は新記事＋差分）

---

## 3. ゴール（フェーズ2の成果物）
### 3.1 ツールが生成する成果物（必須）
1) **記事ごとの解析レポート（最重要）**
- `article_report.csv`（推奨）または `article_report.jsonl`
- 1記事1行で、判定の根拠となる数値を持つ

2) **集計結果（機械可読）**
- `style_profile.json`
- `article_report` から計算した分布・平均・中央値などを格納
- ※ここには「文章（ガイド本文）」を入れない（薄くなる原因なので）

### 3.2 ChatGPTが生成・更新する成果物（最終成果物）
- `style_guide_final.md`（あなた専用の「です・ます」文体ルール／構成ルール）
- `blueprints_final.md`（イベント型／定期振り返り型テンプレ）
- （任意）`do_dont.md`（混在防止、ノイズ除外ルール、運用メモ）

---

## 4. 入力（前提）
- 既存フェーズ1で生成済みのコーパス：
  - `out_articles/articles/*.md`（1記事=1md、YAMLフロントマター付き）
- 初回にChatGPTへ渡すための結合版：
  - `all_articles.md`（全記事を結合したもの）

---

## 5. ツール実装スコープ（Codexに実装させる範囲）
既存の Notion抽出（フェーズ1）には手を入れず、**抽出済みmdを解析する後段コマンド**を整備する。

### 5.1 新/改修コマンド
- `analyze-style`
  - 入力：`--in <ARTICLES_DIR>`（例：`out_articles/articles`）
  - 出力：`--out <STYLE_DIR>`（例：`out_articles/style`）
  - 生成物：`article_report.csv`、`style_profile.json`
  - 既存で `style_guide.md` / `blueprints.md` を生成している場合は、**生成を停止**するか、**オプションで無効化**する

（任意）
- `annotate-tone`
  - YAMLへの `tone` / `article_kind` 書き戻し（必要なら）

### 5.2 article_report の仕様（必須カラム）
最低限、以下を出力する（CSV推奨）。

- `path`
- `title`（frontmatterから）
- `publish_date`（frontmatterから）
- `types`（frontmatterから）
- `length_chars`（本文文字数）
- `lines`（`splitlines()`の行数）
- `paragraphs`（空行区切り or 段落推定）
- `has_toc`（`## 目次` など）
- `h1_count` / `h2_count` / `h3_count`（行頭見出しカウント）
- `quote_lines`（`^>` 行数）
- `bullet_lines`（`^- ` / `^\* ` / `^\d+\.` 行数）
- `code_blocks`（```ブロック数）
- `dialogue_marks`（`「` or `」` の数）
- `tone`（polite/plain/mixed/unknown）
- `polite_score` / `plain_score`（根拠）
- `article_kind`（event/periodic/unknown）
- `kind_reason`（例：`toc_and_h2>=4` など、簡単な根拠文字列）

### 5.3 style_profile.json の仕様（概要）
- `corpus_size`
- `tone_distribution`
- `kind_distribution`
- `toc_rate`
- `h2_count` の統計（mean/median/pXX）
- `length_chars` の統計
- `paragraphs` の統計
- 解析設定（threshold, min_len, exclude_quote 等）

---

## 6. 解析ロジックの注意点（品質担保）
### 6.1 改行を潰さない
- `\n` をスペースに置換する等の正規化を禁止
- 行頭判定（`^##`、`^>`、`^-`）が成立することが前提

### 6.2 ノイズ除去（推奨）
以下のような「記事本文以外の混入」を検出・除外（少なくとも phrase 抽出や統計の妨げにならないようにする）。

- `すべて表示`
- URLカード由来の行（末尾にドメインのみ、`http` / `www.` を含む等）
- 画像キャプションの定型（必要なら）

※本計画では「文章の頻出フレーズ抽出」は必須ではないため、まずは `article_report` の安定化を優先する。

### 6.3 tone 判定の注意（会話に引っ張られない）
- 可能なら引用行（`>`）やコードブロックはスコア計算から除外
- `だ` の単独カウントが過剰になりやすいので、`である/だった/であった` なども併用し、閾値で調整できるようにする

---

## 7. ChatGPT運用（APIキーなし）
### 7.1 初回（Style Guide v1 作成）
ChatGPTへ渡すもの：
- `all_articles.md`（全記事）
- `article_report.csv`
- `style_profile.json`

ChatGPTに依頼して生成するもの：
- `style_guide_final.md`（今後は「です・ます」固定、構成・見出し・締めなど）
- `blueprints_final.md`（イベント型／定期振り返り型）

### 7.2 2回目以降（差分更新）
- 新記事md（1本）
- 更新後 `article_report.csv`（できれば差分が分かる形）
- 更新後 `style_profile.json`

ChatGPTに依頼：
- `style_guide_final.md` と `blueprints_final.md` の追記・微調整

---

## 8. 完了条件（DoD）
- `analyze-style` を実行すると、安定して `article_report.csv` と `style_profile.json` が生成される
- `article_report.csv` の `lines` / `paragraphs` / `h2_count` 等が不自然な固定値にならない（例：全件 paragraphs=1 など）
- 初回は ChatGPT に `all_articles.md` + `article_report` + `style_profile` を渡すだけで、最終版ガイドとテンプレが作れる
- 以後、新記事追加→Notion保存→ツール実行→ChatGPT更新、の運用が回る
