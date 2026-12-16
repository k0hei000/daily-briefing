# Daily Briefing

毎朝、関心トピックのニュースを集めてダッシュボードとポッドキャスト台本にまとめる個人用リポジトリ。
Claude Code の Routine（スケジュール実行）で自動更新されます。

- **ダッシュボード**: https://claude.ai/artifact/YSj9M9tagvGjk5NFrn91UK （非公開・本人のみ閲覧可）
- **更新時刻**: 毎朝 5:43（日本時間）

## 使い方

| やりたいこと | 方法 |
| --- | --- |
| 今日のニュースを見る | ダッシュボードを開く。カードをタップで詳細、上のチップでトピック絞り込み |
| ポッドキャストを聞く | 画面下の ▶ を押す（端末の日本語音声で読み上げ）。「台本」で全文表示、行タップでそこから再生 |
| 過去の日を見る | 上部の日付セレクタ／前日・翌日ボタン（最大30日分） |
| 月のまとめを見る | 毎月1日に前月分が別ページで公開される（URL は `config.json` の `monthly`） |
| トピックを足す・消す | `topics.yaml` を編集して push（Claude Code に「トピックに◯◯を追加して」と頼んでもOK） |
| 手動で今すぐ更新 | Claude Code でこのリポジトリを開き「今日のブリーフィングを作って」 |

## 仕組み

```
Routine (毎朝)
  └─ prompts/daily-run.md の手順を実行
       1. topics.yaml を読む
       2. トピックごとに WebSearch で収集（サブエージェント並列）
       3. data/briefings/YYYY-MM-DD.json を書く（記事＋ポッドキャスト台本）
       4. python3 scripts/build.py → dist/index.html
       5. git commit & push
       6. dist/index.html を claude.ai Artifact に再公開
       7. 毎月1日だけ: prompts/monthly-run.md で前月のまとめページを作る
```

トピック: AI活用事例 / 日本のポーカー業界 / 国内外の大型ニュース / 鍼灸業界 / お金・資産形成 / 藤沢・湘南の地元情報

ローカルで確認: `python3 scripts/build.py` 後に `dist/index.html` をブラウザで開く。
