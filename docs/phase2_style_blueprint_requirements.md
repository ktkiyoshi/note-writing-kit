# フェーズ2：記事コーパスの文体・構成分析（Style Guide / Blueprint生成）要件定義書（Codex実装依頼用）

## 1. 目的
既にローカルに生成済みの「1記事=1Markdown」コーパス（例：`out_articles/articles/*.md`）を入力として、以下を自動生成する。

- **Style Guide（文体ガイド）※本フェーズでは生成しない**：今後の記事生成・編集時のルール（特に「です・ます」統一）を固定化
- **Blueprint（記事骨格テンプレ）※本フェーズでは生成しない**：少なくとも2系統（イベント型／定期振り返り型）
- **Style Profile（機械可読な特徴量）**：後続フェーズ（検索/RAG/生成）で利用できる統計情報
- （任意）**記事ごとの tone（polite/plain/mixed）注釈**：丁寧口調の優先参照やフィルタに使う

本フェーズは **Notion API や抽出処理（フェーズ1）には手を入れず**、抽出済みのmdを対象にした後段処理として実装する。

---

## 2. 対象入力（前提）
### 2.1 入力ファイル
- 1記事=1ファイルのMarkdown（UTF-8）
- 各ファイル先頭にYAMLフロントマターがある想定（例）
  ```md
  ---
  title: "..."
  publish_date: "YYYY-MM-DD"
  types: ["育児"]
  url: "..."
  notion_page_id: "..."
  source: "notion"
  ---
  本文...
  ```

### 2.2 想定ディレクトリ
- 入力：`<IN_DIR>`（例：`./out_articles/articles`）
- 出力：`<OUT_DIR>`（例：`./out_articles/style`）

---

## 3. 機能要件

### 3.1 コーパス読込
- 指定ディレクトリ配下の `*.md` を全件読み込む
- YAMLフロントマターをパースし、本文と分離する
- YAMLが欠落/壊れている場合も、可能な範囲で処理継続（警告ログを出す）

### 3.2 tone（口調）判定（必須）
各記事本文について `tone` を判定し、集計する。

- `polite`：丁寧口調（です・ます）優勢
- `plain`：常体（だ・である）優勢
- `mixed`：両方が一定以上混在
- `unknown`：判定不可（本文が短すぎる等）

#### 判定ルール（MVP）
- politeスコア：`です/ます/でした/ません/でしょう` 等の出現数
- plainスコア：`だ/である/だった/であった` 等の出現数
- 引用行（`>`で始まる行）・コードブロックは **スコア計算から除外**（任意だが推奨）
- しきい値は設定可能（`--tone-threshold` 等） ※判定は本文文字数ベース
  - 例：`polite_score >= plain_score * 1.5` なら polite、逆なら plain、両方一定以上なら mixed

### 3.3 構成特徴量の抽出（必須）
各記事から以下の特徴を抽出し、集計する。

- 目次の有無（`## 目次` or `# 目次` など）
- 見出し数（H1/H2/H3）
- 引用ブロック行数（`>`）
- 箇条書き数（`- ` / `* ` / `1. `）
- コードブロック有無（```）
- 記事文字数（本文）
- 段落数（空行区切り）
- セリフ頻度（`「` `」` の数、もしくは引用符パターン）

### 3.4 記事タイプ（Blueprint種別）推定（必須）
記事を少なくとも以下の2種に分類する（機械判定）：

- `event`：単発イベント型（1つの出来事を追う）
- `periodic`：定期振り返り型（複数トピックを章立て）

#### 推定ルール（MVP）
- 目次があり、H2が多く、章題が多様 → periodic
- H2が少なく、時系列の叙述が中心 → event
- 不確実な場合は `unknown` としてよい（後で改善）

### 3.5 成果物の生成（必須）
以下の成果物を出力する。

1) **`article_report.csv` / `article_report.jsonl`（記事ごとの解析レポート）**
- 1記事1行で、判定の根拠となる数値を持つ
- 必須カラムは 3.5.1 を参照

2) **`style_profile.json`（機械可読）**
- `article_report` から計算した分布・平均・中央値・pXX を格納
- 文章（ガイド本文）は含めない

3) （任意）**YAMLへの注釈追記**（`--write-back`）
- `tone`, `article_kind`, `analysis_version` を追記/更新


### 3.5.1 article_report の必須カラム
- `path`
- `title`
- `publish_date`
- `types`
- `length_chars`
- `lines`
- `paragraphs`
- `has_toc`
- `h1_count` / `h2_count` / `h3_count`
- `quote_lines`
- `bullet_lines`
- `code_blocks`
- `dialogue_marks`
- `tone`
- `polite_score` / `plain_score`
- `article_kind`
- `kind_reason`

### 3.6 （任意）YAMLへの注釈追記
- `--write-back` 指定時、各記事のYAMLに以下を追記/更新できる
  - `tone: polite|plain|mixed|unknown`
  - `article_kind: event|periodic|unknown`
  - `analysis_version: "vX.Y"`
- 既にキーがある場合の挙動はオプション化（上書き/保持）

---

## 4. CLI要件
### 4.1 コマンド
- `python -m style_blueprint --in <IN_DIR> --out <OUT_DIR> [options]`

### 4.2 主なオプション
- `--in`（必須）：記事mdディレクトリ
- `--out`（必須）：出力先ディレクトリ
- `--write-back`（任意）：YAMLへ注釈追記
- `--exclude-quote`（任意・既定ON）：引用行をスコア計算除外
- `--tone-threshold`（任意）：polite/plain判定の倍率しきい値（例：1.5）
- `--min-token`（任意）：判定に必要な最小文字数
- `--log-level`（任意）：INFO/WARN/DEBUG

---

## 5. 非機能要件
- Python 3.11+ 推奨（ただし既存ツールに合わせる）
- 依存は最小限（標準ライブラリ＋既存のyamlパーサ等）
- 大量ファイル（~200件）でも数秒〜十数秒程度で完了すること
- エラー耐性：壊れたmdがあっても全体は処理継続

---

## 6. 完成条件（DoD）
- 指定ディレクトリのmdを解析し、`article_report.csv` / `article_report.jsonl` / `style_profile.json` を生成できる
- `article_report` に tone 判定と記事タイプ推定の根拠が含まれる
- （任意）`--write-back` でYAML注釈を追記できる
