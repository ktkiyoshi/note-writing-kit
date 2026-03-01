# フェーズ2：記事コーパスの文体・構成分析（Style Guide / Blueprint生成）設計書

## 1. 全体アーキテクチャ
フェーズ1（Notion→Markdown抽出）で生成された記事mdを入力に、解析→成果物生成を行う「後段バッチ」。

- 入力：`articles/*.md`
- 出力：`style/article_report.csv`, `style/article_report.jsonl`, `style/style_profile.json` など

Notion API呼び出しは行わない（責務分離）。

---

## 2. モジュール構成（推奨）
既存の `notion-toolbox` に合わせ、以下の新規モジュール（またはパッケージ）を追加する。

- `corpus_reader`
  - `load_markdown(path) -> (frontmatter_dict, body_text)`
  - 文字コード/例外耐性、YAML欠落時のフォールバック

- `tone_classifier`
  - `classify(body_text, *, exclude_quote=True, exclude_code=True, threshold=1.5, min_len=200) -> ToneResult`  ※min_lenは文字数
  - `ToneResult = {tone, polite_score, plain_score, details}`

- `structure_analyzer`
  - `extract_features(body_text) -> FeatureDict`
  - 特徴量：目次有無、見出し数、引用行数、箇条書き数、コードブロック数、長さ、段落、セリフ頻度 等

- `article_kind_classifier`
  - `guess_kind(features) -> ("event"|"periodic"|"unknown", reason)`
  - MVPはルールベース（目次/見出し数/セリフ見出し 等）

- `report_writer`
  - `write_article_report(records, out_dir)`
  - `write_style_profile(stats, out_dir)`

- `cli`
  - argparseでコマンド定義
  - 走査→解析→統計→出力→（任意）write-back の実行制御

## 3. データモデル

### 3.1 ArticleRecord
```python
class ArticleRecord(TypedDict):
    path: str
    title: str | None
    publish_date: str | None
    types: list[str]
    length_chars: int
    lines: int
    paragraphs: int
    has_toc: bool
    h1_count: int
    h2_count: int
    h3_count: int
    quote_lines: int
    bullet_lines: int
    code_blocks: int
    dialogue_marks: int
    tone: Literal["polite","plain","mixed","unknown"]
    polite_score: int
    plain_score: int
    article_kind: Literal["event","periodic","unknown"]
    kind_reason: str
```
### 3.2 CorpusStats（集計結果）
- corpus_size
- tone分布
- kind分布
- 目次率
- 見出し数の平均/中央値/p25/p75/p90
- 長さ（文字数）の平均/中央値/p25/p75/p90
- 段落数の平均/中央値/p25/p75/p90
- 引用行数/箇条書き数/セリフ頻度の平均/中央値/p25/p75/p90
- code_block_rate
- 解析設定（threshold/min_len/exclude flags）

## 4. 解析アルゴリズム（MVP）

### 4.1 前処理
- CRLF/LF 正規化
- コードブロック（```〜```）を除外可能
- 引用行（`>`）を除外可能

### 4.2 tone判定（ルールベース）
- polite tokens: `["です","ます","でした","ません","でしょう","でした。","ます。"]`
- plain tokens: `["だ","である","だった","であった"]`
- カウントは「出現回数」で十分（形態素解析なし）
- mixed判定：双方のスコアが一定以上（例：両方10以上）かつ比率が拮抗

### 4.3 構成特徴量抽出
- 見出し：正規表現で `^#{1,3}\s+` を数える
- 目次：`^##\s+目次` を検出
- 引用：`^>` 行数
- 箇条書き：`^- `, `^\* `, `^\d+\. ` 行数
- セリフ：`「` と `」` の出現数（片側だけ多い場合は注意ログ）
- 段落：空行区切りのブロック数

### 4.4 kind推定（event/periodic）
- periodic寄り条件（例）
  - 目次あり AND H2見出し >= 4
  - or セリフ見出し（`## 「`）が複数
- event寄り条件（例）
  - H2見出し <= 3 AND 目次なし
- どちらも満たさない場合は unknown

---

## 5. 出力設計

### 5.1 `article_report.csv` / `article_report.jsonl`
- 1記事ごとの解析レコード一覧

### 5.2 `style_profile.json`
- 集計結果（平均/中央値/p25/p75/p90）

### 5.3 （任意）YAML write-back
- `tone`, `article_kind`, `analysis_version` を追記/更新

## 6. YAML write-back 設計（任意）
- 既存YAMLにキー追加する場合は、以下の戦略を推奨
  - YAMLパーサでdict化→キー更新→YAML再生成→本文と結合
  - 既存キー順序は多少崩れても許容（DoD外）
- 追記キー例
  - `tone`, `article_kind`, `analysis_version`
- 安全策
  - `--dry-run` で変更対象ファイル一覧のみ表示
  - `--backup` で `.bak` 作成（任意）

---

## 7. テスト方針
- `tone_classifier` のユニットテスト
  - polite優勢/ plain優勢/ mixed/ unknown
- `structure_analyzer` のユニットテスト
  - 目次検出、見出し数、引用数、箇条書き数
- `kind_classifier` のユニットテスト
  - periodic/event/unknown の境界ケース
- 結合テスト
  - サンプルmdディレクトリ→成果物が生成されること

---

## 8. 互換性・運用
- 既存のフェーズ1出力形式（YAML+本文）を前提とする
- 将来、EmbeddingやRAGを導入する場合でも
  - `style_profile.json` と `tone` 注釈がそのまま利用できる
