# note-writing-kit

Notion の日記DB・note記事DBを取得し、note記事のドラフトを作るためのツール。使い方は README.md を参照。

## スキル
- `.claude/skills/` の draft-note / update-style / update-style-guide は、このリポジトリのモジュールと `out_*/` を前提にした専用スキル
- スキルの手順とコード（特に出力ファイル名）は一緒に変わるので、変更するときは同じコミットにまとめる

## データの扱い
- `out_*/`（日記・記事・ドラフト）は家族のプライベートな記録。`.gitignore` 済みで、コミットしない
- `.env` に Notion のトークンがある。中身を出力・コミットしない
- 日記サマリーとドラフトのファイル名は `{期間}_{all|タグ1-タグ2}.md`。条件が違えば別ファイルになる

## 環境
- Python 3.10 以上（pyenv の 3.13.6 を使用）。`/usr/bin/python3`（3.9）では動かない
- pyenv の Python は Homebrew の `openssl@3` に依存している。`SSL module is not available` が出たら `brew install openssl@3`

## テスト
- `python -m pytest -q`
- `tests/test_empty_output.py` は `format_summary` の引数変更に追従しておらず、以前から失敗している
