---
name: update-style-guide
description: 記事コーパスとスタイルプロファイルをもとに、執筆スタイルガイド（style_guide / blueprints / do_dont）を差分更新する。/update-style の実行後に使う。
---

# update-style-guide

記事コーパスの最新データをもとに、執筆スタイルガイドを更新します。
外部APIは一切使用せず、Claude Code自身がガイドを生成・更新します。

## 使い方

```
/update-style-guide
```

## 前提条件

- `out_articles/stats/style_profile.json` が存在すること（なければ先に `/update-style` を実行）
- `out_articles/articles/` に記事ファイルが存在すること

## 実行手順

作業ディレクトリは note-writing-kit リポジトリのルートです。このスキルのベースディレクトリ（`<ルート>/.claude/skills/update-style-guide/`）の3つ上の階層にあたります。以下のコマンドではこれを `{root}` と書きます。実行するときは絶対パスに置き換えてください。

### Step 1: 材料を読み込む

以下をすべて読み込んでください:

1. **スタイルプロファイル**: `out_articles/stats/style_profile.json`
2. **記事レポート**: `out_articles/stats/article_report.jsonl`（全行）
3. **記事サンプル（直近10件）**: `out_articles/articles/` 内の最新10ファイルの本文（フロントマター除く）
4. **現行ガイド（ベースライン）**:
   - `out_articles/styles/style_guide_final.md`（存在する場合）
   - `out_articles/styles/blueprints_final.md`（存在する場合）
   - `out_articles/styles/do_dont_final.md`（存在する場合）

### Step 2: 初回か更新かを判定する

`out_articles/styles/style_guide_final.md` が存在するかどうかで動作を切り替えてください。

**初回（ファイルが存在しない場合）:**
- 既存ガイドへの配慮は不要です
- 記事サンプルと style_profile.json のみをもとに、ゼロから3ファイルを生成してください

**更新（ファイルが存在する場合）:**
- 「全面作り直し」ではなく**差分更新**を行います
- 現行ガイドをベースラインとして維持しながら、変えるべき点・追加すべき点のみ反映してください

### Step 3: 3つのガイドファイルを更新・生成

以下の3ファイルをそれぞれ生成し、保存してください。

#### out_articles/styles/style_guide_final.md
- 文体（です・ます / だ・である / 混在の傾向と指針）
- 冒頭の書き方パターン
- 見出し構成の典型パターン（H2/H3の使い方）
- 段落の長さ・密度
- 会話・セリフの使い方
- 締めくくりの傾向
- 文字数の目安

#### out_articles/styles/blueprints_final.md
- 記事タイプ別（イベント記録型 / 定期振り返り型）の構成テンプレート
- 各タイプの見出し例・流れ・分量感

#### out_articles/styles/do_dont_final.md
- 避けるべき表現・パターン（過去記事で見られた逸脱例）
- 一貫して守られているルール
- 混在防止のための注意事項

### Step 4: 更新サマリーを報告

何を変更・追加・削除したか、簡潔にサマリーを表示してください。
