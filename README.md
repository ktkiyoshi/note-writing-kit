# note-writing-kit

Notionの日記から、過去記事の文体に沿ったnote記事の下書きを作るためのツール一式（ローカルCLI + Claude Code Skills）。日記と過去記事はNotionから取得します。

## Skills 概要

`.claude/skills/<スキル名>/SKILL.md` に定義しています。このリポジトリで起動した Claude Code なら、起動直後から `/draft-note` などで使えます。

上の階層（例: `/Users/kodamat/Claude`）で起動した場合、起動直後の `/` の候補には出てきません。Claude がこのリポジトリのファイルを読んだり編集したりした時点で読み込まれ、`projects/note-writing-kit:draft-note` のような場所付きの名前で使えるようになります（例: 「note-writing-kit で11月のドラフトを作って」と頼む）。

| Skill | 説明 |
|-------|------|
| `/update-style` | Notionの記事DBを取得し、スタイルプロファイルを更新する |
| `/update-style-guide` | 記事コーパスをClaudeが読み、執筆スタイルガイドを生成・更新する |
| `/draft-note` | 指定期間の日記からnote記事ドラフトを生成する |

---

## 使い方 — 日記ドラフトを書く流れ

### 0. 初回セットアップ

依存パッケージをインストール:

```bash
pip install requests
```

Python 3.10 以上が必要です（macOS 標準の 3.9 では動きません）。pyenv の Python が Homebrew の OpenSSL を参照している場合、`brew upgrade` などで `openssl@3` が消えると `SSL module is not available` で Notion に接続できなくなります。そのときは `brew install openssl@3` で戻せます。

`.env` を作成して環境変数を設定:

```env
NOTION_TOKEN=secret_xxx
NOTION_DATABASE_ID=xxxx           # 日記DB
NOTION_DATABASE_ID_ARTICLES=yyyy  # note記事DB
```

### 1. スタイルコーパスを更新する — `/update-style`

Notionの記事DBからローカルに記事を取得し、スタイルプロファイルを生成します。  
**初回、およびnoteに新記事を投稿したタイミングで実行してください。**

```
/update-style
```

差分のみ取得したい場合:

```
/update-style --since YYYY-MM-DD
```

| オプション | 必須 | 説明 |
|-----------|------|------|
| `--since YYYY-MM-DD` | 任意 | 指定日以降の新着記事のみ取得。省略時は全期間（既存ファイルはスキップ） |

**成果物:**

```
out_articles/
  articles/      *.md          記事ファイル
  stats/         style_profile.json   統計集計
                 article_report.csv   記事ごとの特徴量
  index.jsonl
```

### 2. スタイルガイドを再生成する — `/update-style-guide`

記事コーパスをClaudeが読み、執筆スタイルガイドを生成・更新します。  
**`/update-style` 実行後、または数本まとめて記事が溜まったタイミングで実行してください。**

```
/update-style-guide
```

オプションなし。`out_articles/stats/` が空の場合はゼロから新規生成、存在する場合は差分更新。

**成果物:**

```
out_articles/styles/
  style_guide_final.md    文体・構成・表現ガイド
  blueprints_final.md     記事タイプ別テンプレート
  do_dont_final.md        避けるべき表現・注意事項
```

### 3. ドラフトを生成する — `/draft-note`

指定期間の日記を取得し、スタイルガイドに沿ったnote記事ドラフトを生成します。  
外部APIは使用せず、Claude Code 自身がドラフトを生成します。

```
/draft-note --start YYYY-MM-DD --end YYYY-MM-DD
```

テーマや絞り込みを指定する場合:

```
/draft-note --start YYYY-MM-DD --end YYYY-MM-DD --tags 育児,日常 --topic 娘の成長記録
```

| オプション | 必須 | 説明 |
|-----------|------|------|
| `--start YYYY-MM-DD` | 必須 | 日記の取得開始日 |
| `--end YYYY-MM-DD` | 必須 | 日記の取得終了日 |
| `--tags タグ1,タグ2` | 任意 | 日記のタグ絞り込み（カンマ区切り、OR） |
| `--topic テーマ` | 任意 | 記事テーマのヒント。省略時はClaudeが自動選択 |

**成果物:**

```
out_diaries/   summary_{start}_to_{end}_{suffix}.md   日記の生テキスト（中間ファイル）
out_drafts/    draft_{start}_to_{end}_{suffix}.md     ドラフト本文＋制作メモ
```

`{suffix}` は取得条件です。`--tags` なしなら `all`、ありなら指定順にタグを `-` でつないだもの（例: `育児-旅行`）になります。条件が違えば別のファイルになるので、上書きされません。

---

## Appendix: Python スクリプト

Skills から内部的に呼び出されるモジュール。直接実行することも可能。

### diary_summary

Notionの日記DBから期間指定で日記を抽出し、Markdownで保存します。

```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --out ./out_diaries
```

タグ絞り込み（OR検索）:

```bash
python -m diary_summary --start 2026-01-01 --end 2026-01-31 --tags 仕事,旅行
```

| オプション | 説明 |
|-----------|------|
| `--start` / `--end` | 取得期間（必須） |
| `--tags` | タグ絞り込み（カンマ区切り、OR） |
| `--out` | 出力ディレクトリ（省略時 `./out_diaries`） |

出力: `out_diaries/summary_YYYY-MM-DD_to_YYYY-MM-DD_{all|タグ1-タグ2}.md`

### article_corpus

Notionのnote記事DBから本文をMarkdownで抽出します。

```bash
python -m article_corpus --skip-existing --out ./out_articles
```

期間・種別を指定する場合:

```bash
python -m article_corpus --start 2026-01-01 --end 2026-03-31 --types 育児 --out ./out_articles
```

| オプション | 説明 |
|-----------|------|
| `--start` / `--end` | 取得期間 |
| `--types` | 記事種別絞り込み |
| `--skip-existing` | 既存ファイルをスキップ（差分取得） |
| `--out` | 出力ディレクトリ（省略時 `./out_articles`） |

出力: `out_articles/articles/YYYY-MM-DD_<title>.md`（YAMLメタデータ付き）

### style_blueprint

記事コーパスを解析して、`article_report` と `style_profile` を生成します。

```bash
python -m style_blueprint --in ./out_articles/articles --out ./out_articles/stats
```

`--write-back` を付けると各記事YAMLに `tone` と `article_kind` を追記します。

| オプション | 説明 |
|-----------|------|
| `--in` | 記事ディレクトリ |
| `--out` | 出力ディレクトリ |
| `--write-back` | YAMLに解析結果を書き戻す |

出力: `article_report.csv` / `article_report.jsonl` / `style_profile.json`
