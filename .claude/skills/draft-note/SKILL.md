---
name: draft-note
description: Notionの日記DBから指定期間の日記を取得し、過去のnote記事のスタイルに沿った記事ドラフトを生成する。月次振り返りなどnoteの下書きを作るときに使う。
argument-hint: "--start YYYY-MM-DD --end YYYY-MM-DD [--tags タグ1,タグ2] [--topic テーマ]"
---

# draft-note

Notionの日記DBから指定期間の日記を取得し、過去記事のスタイルに沿ったnoteドラフトを生成します。
外部APIは一切使用せず、Claude Code自身がドラフトを生成します。

## 使い方

```
/draft-note --start YYYY-MM-DD --end YYYY-MM-DD [--tags タグ1,タグ2] [--topic テーマヒント]
```

## 実行手順

作業ディレクトリは note-writing-kit リポジトリのルートです。このスキルのベースディレクトリ（`<ルート>/.claude/skills/draft-note/`）の3つ上の階層にあたります。以下のコマンドではこれを `{root}` と書きます。実行するときは絶対パスに置き換えてください。

### Step 1: 引数を解析

ユーザーの引数（`$ARGUMENTS`）から `--start`、`--end`、`--tags`（任意）、`--topic`（任意）を抽出してください。
`--start` と `--end` は必須です。どちらか欠けている場合は確認してください。

### Step 2: 日記サマリーを取得

diary_summary を実行して日記データを取得します（summarizer は manual = API不使用）。

```bash
cd {root} && python -m diary_summary --start {start} --end {end} --out ./out_diaries --summarizer manual
```

`--tags` が指定されている場合は `--tags {tags}` を追加:
```bash
cd {root} && python -m diary_summary --start {start} --end {end} --tags {tags} --out ./out_diaries --summarizer manual
```

出力ファイル: `out_diaries/summary_{start}_to_{end}_{suffix}.md`

`{suffix}` は取得条件を表し、以降のファイル名でも同じものを使います。
- `--tags` なし → `all`
- `--tags` あり → 指定したタグを、指定した順に `-` でつないだもの（例: `--tags 育児,旅行` → `育児-旅行`）

実際のパスは、コマンドの出力に出る `Wrote out_diaries/...` の行で確認してください。

### Step 3: スタイルプロファイルを確認

`out_articles/stats/style_profile.json` が存在するか確認してください。
存在しない場合は `/update-style` を先に実行するよう案内してください。

### Step 4: ファイルを読み込む

以下を読み込んでください:

1. **日記サマリー**: `out_diaries/summary_{start}_to_{end}_{suffix}.md`
2. **スタイルプロファイル**: `out_articles/stats/style_profile.json`
3. **記事サンプル（直近5件）**: `out_articles/articles/` 内の最新5ファイルの本文（フロントマター除く）
4. **執筆スタイルガイド（存在する場合）**:
   - `out_articles/styles/style_guide_final.md`
   - `out_articles/styles/blueprints_final.md`
   - `out_articles/styles/do_dont_final.md`

   これらが存在する場合は、style_profile.json の統計値より**こちらを優先**してください。より具体的な執筆指針が書かれています。

### Step 5: Blueprintを選択して宣言する

`blueprints_final.md` の末尾にある「Blueprint選択の目安」表を参照し、日記の内容と期間に基づいて最適なBlueprintを選択してください。

選択後、ドラフト生成を始める前に以下の形式で必ず宣言してください：

```
**Blueprint選択: [A / B / B2 / C]（[タイプ名]）**
理由: [日記内容・期間・テーマをもとに選んだ根拠を1〜2文で]
```

例：
```
**Blueprint選択: B2（定期振り返り型・テーマ章立て）**
理由: 対象期間が2ヶ月以上あり複数の出来事があるため振り返り型が適切。カテゴリ整理よりも印象的な出来事を物語として束ねる章立てが内容に合うと判断。
```

### Step 6: ドラフトを生成

読み込んだ内容をもとに、以下の指針でnote記事のドラフトをMarkdownで生成してください。

**スタイルガイド（style_profile.json から自動解釈）:**
- tone_distribution をもとに文体を決定（polite多 → です・ます、plain多 → だ・である、拮抗 → 内容に合わせて選択）
- length_chars.median を目安の文字数とする
- h2_count.median を目安のH2見出し数とする
- toc_rate が 0.5 以上なら目次を付ける
- speech_count.median が高い場合は会話・セリフを「」で積極的に引用する

**記事サンプルからの学習:**
- 直近5件の記事の書き出しパターン、見出し付け方、締めくくり方を参考にする

**出力形式:**

ファイルの冒頭には、生成条件を記録したフロントマターを必ず入れてください。noteに貼り付けるときは、この部分を除いて本文だけをコピーします。

- `tags` は `--tags` に指定した値。未指定なら `(all)` と書く
- `topic` は `--topic` に指定した値。未指定なら `(auto)` とし、自分で選んだテーマを `topic_chosen` に書く
- `diary_count` は日記サマリーの「件数」の値

```
---
period: {start} 〜 {end}
tags: {tags または (all)}
topic: {topic または (auto)}
topic_chosen: {自分で選んだテーマ（topic が (auto) の場合のみ）}
diary_summary: out_diaries/summary_{start}_to_{end}_{suffix}.md
diary_count: {件数}
blueprint: {選択した Blueprint}
tone: {です・ます体 / だ・である体}
generated: {生成日 YYYY-MM-DD}
command: /draft-note --start {start} --end {end} [--tags ...] [--topic ...]
---

# タイトル

（本文 Markdown）

---

## 制作メモ（非公開）
- 参照日記: YYYY-MM-DD「タイトル」
- ...
```

`--topic` が指定されている場合はそのテーマで記事を構成してください。
省略されている場合は日記の内容から最も記事になりそうなテーマを自分で選んでください。

### Step 7: ドラフトを保存して報告

生成したドラフトを `out_drafts/draft_{start}_to_{end}_{suffix}.md` に保存し、ファイルパスと記事タイトルを報告してください。
`{suffix}` は Step 2 の日記サマリーと同じものです。
同じ名前のドラフトが既にある場合は、上書きしてよいか確認してください。断られた場合は、`_v2` のように末尾に番号を付けた名前で保存します。
`out_drafts/` ディレクトリが存在しない場合は作成してください。
