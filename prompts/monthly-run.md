# 月のまとめ（前月分）の作成手順

毎月1日、デイリーの手順（`prompts/daily-run.md`）の最後に続けて実行します。
目的は、ある日見逃した重要ニュースも月のまとめで確実に拾えるようにすることです。
形式は毎日のダッシュボードと同じで、前月に出したカードから重要度の高いものだけを厳選します。

## 1. 対象を決める

- `MONTH` = 前月（例: 1月1日に実行するなら `2026-12`）。
  `TZ=Asia/Tokyo date -d "$(TZ=Asia/Tokyo date +%Y-%m-01) -1 day" +%Y-%m`
- 対象は `data/briefings/MONTH-*.json` すべて
  （デイリー手順の 0-4 で、公開中のダッシュボードから抜けている日を戻しておくこと）。
- `config.json` の `monthly` に `MONTH` が既にあれば、その月は作り直して同じページを更新する。

## 2. カードを選ぶ（ここは Claude が判断する）

1. 対象の全カードを日付・id・重要度・見出し・概要で一覧にして読む。
2. 選ぶ基準:
   - 原則は重要度3。カードが少ないトピック（ポーカー・鍼灸・地元情報など）は重要度2も入れてよい。
   - 目安は全体で25〜35件。トピックごとに偏りすぎないようにする。
   - 同じ話題の続報（【続報】など）は1枚にまとめる。いちばん重要な回をメインにし、ほかは follow-up として付ける。
   - 0件のトピックはそのままでよい（ページに「この期間は特筆すべきニュースはありませんでした」と出る）。
3. 選んだ結果を計画ファイル `data/monthly/plans/MONTH.json` に書く。形式は `scripts/make_monthly.py` の
   先頭の説明と、例の `data/monthly/plans/2026-11.json` を参照。
   - `period`: 例 `12月1日〜31日`（データがある範囲）
   - `headline`: その月をひとことで（1〜2文）
   - `podcast`: アオイとケンの掛け合い台本。デイリーと同じルールで、長さは約2,000〜3,000字。
     構成は「オープニング（対象期間）→ トピックごとの重要ニュース → その月これだけ覚えておけばOK を3点」。

## 3. 組み立てとビルド

```bash
python3 scripts/make_monthly.py data/monthly/plans/MONTH.json
python3 scripts/build.py
```

`dist/monthly/MONTH.html` ができる。エラーが出たら計画ファイルを直して再実行する。

## 4. 公開

- `config.json` の `monthly.MONTH.url` があれば、その URL に `dist/monthly/MONTH.html` を再公開する
  （Artifact ツールで先に `action: "read"` してから、`url` と `file_path` を渡して publish）。
- 無ければ新規に公開する（`file_path: dist/monthly/MONTH.html`、icon: `news`）。
  返ってきた URL を `config.json` の `monthly` に `"MONTH": {"url": "..."}` として追記する。
- 毎日のダッシュボードの URL（`artifact`）には公開しないこと。別ページにする。

## 5. 保存と報告

- `git add -A && git commit -m "monthly: MONTH"` して push（失敗しても公開は済んでいるので先へ進む）。
- 完了報告に、月のまとめの URL と件数、ひとこと要約を加える。
