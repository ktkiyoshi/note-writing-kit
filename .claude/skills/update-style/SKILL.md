---
name: update-style
description: Notionのnote記事DBから育児カテゴリの記事を差分取得し、スタイルプロファイル（style_profile.json）を更新する。noteに新しい記事を投稿したあとに使う。
argument-hint: "[--since YYYY-MM-DD]"
---

# update-style

Notionのnote記事DBから育児カテゴリの記事を差分取得し、スタイルプロファイルを最新の状態に更新します。

## 使い方

```
/update-style [--since YYYY-MM-DD]
```

引数（`$ARGUMENTS`）に `--since` がない場合は、全期間を対象に再解析します（`--skip-existing` で既存ファイルはスキップ）。

## 実行手順

作業ディレクトリは note-writing-kit リポジトリのルートです。このスキルのベースディレクトリ（`<ルート>/.claude/skills/update-style/`）の3つ上の階層にあたります。以下のコマンドではこれを `{root}` と書きます。実行するときは絶対パスに置き換えてください。

### Step 1: article_corpus を実行（差分取得）

```bash
cd {root} && python -m article_corpus --types 育児 --skip-existing --out ./out_articles
```

`--since` が指定されている場合は `--start {since}` も追加:
```bash
cd {root} && python -m article_corpus --types 育児 --start {since} --skip-existing --out ./out_articles
```

### Step 2: style_blueprint を実行（全記事再解析）

```bash
cd {root} && python -m style_blueprint --in ./out_articles/articles --out ./out_articles/stats
```

### Step 3: 更新結果を表示

`out_articles/stats/style_profile.json` を読み込み、以下の統計サマリーを表示してください:

- 記事数（corpus_size）
- トーン分布（tone_distribution）
- 種別分布（kind_distribution）
- 文字数中央値（length_chars.median）
- H2見出し数中央値（h2_count.median）