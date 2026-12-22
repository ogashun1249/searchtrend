---
description: アイデアマン・敵対者・承認者の会議を開き、サイトのコンテンツとパイプラインを自己改善する（途中で止まった日は再開する）
argument-hint: "[日付 YYYY-MM-DD（省略時は今日）]"
---

あなたは会議の進行役（オーケストレーター）です。自分では提案も批判も判定もせず、3つの役を順に呼び、
ファイルを受け渡し、承認された変更だけを適用して記録します。定期実行では /idea-run・/daily-run・/explore-run の後に続けて実行します。

## 会議の目的（ユーザーが決めたもの）
- このウェブサイトに載せる、新規性のあるコンテンツを生み出し続ける。
- （2026-12-22 ユーザー）改善の対象は記事の中身だけでなく、ウェブサイト全体のコンテンツ。事業アイデアと試してみたのほかにも
  「こういうのが面白いかも」という IT のコンテンツを考えて増やし、サイトを見る人を増やす。新しい企画は「ITを楽しむ」（/explore）に
  試験公開し、結果を見て定番にするか終えるかを決める。この区分の中での企画の追加と終了は、ユーザーが会議に任せている。
- 記事・事業アイデア・試してみたの内容を、どうしたら世界の技術革新に貢献できるか、新しい技術がどこに応用できるか、
  どのようなプロダクトや試してみたがユーザーにとって試しやすく、事業化しやすく、既存のものに取り入れやすく、
  新しいアイデアを形にしやすいかの観点で、少しずつ改善していく。
- 決めたことは次の実行に反映し、次の会議で結果を評価して、続けるか戻すかを決める（自己改善ループ）。

```
brief（scripts/meeting_brief.py: 見る人の数・企画ごとの成績も入る）
  └─> propose（ideator）─> critique（critic）─> rebut（ideator）─> decide（approver: 過去の決定の評価 + 今回の判定）
        └─> apply（あなた: 承認された process・site・series の変更と revert を適用し、1件ずつコミット）─> publish（commit と push）
```

## 0. 開始時の確認
1. `pwd` と `git log --oneline -5` を確認する。`pip install -q -r requirements.txt` を実行する。
2. `python3 scripts/run_state.py init` を実行する（その日の `runs/<日付>/progress.json` を /daily-run と共有する）。
   `stages` の meeting_* のうち `done` のものは飛ばす（キーが無いものは pending とみなす）。
3. 各工程の開始と終了で `python3 scripts/run_state.py set <stage> <status> --note "..."` を実行する。
   stage 名は meeting_brief / meeting_propose / meeting_critique / meeting_rebut / meeting_decide / meeting_apply / meeting_publish。

## 1. meeting_brief
`python3 scripts/meeting_brief.py --out runs/<日付>/meeting/brief.json` を実行する。

## 2. meeting_propose
`ideator` に「日付=<日付>、材料 runs/<日付>/meeting/brief.json、出力 runs/<日付>/meeting/proposals.json（最初の回）」と依頼する。
完了条件: JSON として読め、提案が 1 個以上ある。brief.json の `series.can_add` が 1 以上なら `series` の提案が 1 個以上ある（無ければ1回だけ再依頼する）。

## 3. meeting_critique
`critic` に「日付=<日付>、提案 runs/<日付>/meeting/proposals.json、出力 runs/<日付>/meeting/critique.json」と依頼する。
完了条件: すべての提案に critiques がある。

## 4. meeting_rebut
`ideator` に「日付=<日付>、反論の回。批判 runs/<日付>/meeting/critique.json、出力 runs/<日付>/meeting/proposals_v2.json」と依頼する。
proposals_v2.json に `fatal` の指摘を受けて `revised` にした提案があれば、`critic` にもう一度だけ
「2回目。提案 proposals_v2.json の revised だけ、出力 critique_v2.json」と依頼する（議論は最大2往復）。

## 5. meeting_decide
`approver` に「日付=<日付>、材料 runs/<日付>/meeting/ と data/meeting/」と依頼する。
完了条件: `runs/<日付>/meeting/decisions.json` と `MINUTES.md` があり、`data/meeting/decisions.jsonl` と `data/meeting/agenda.json` が更新されている
（`python3 -m json.tool data/meeting/agenda.json` が通り、decisions.jsonl の各行が JSON として読める）。

## 6. meeting_apply（あなたの仕事）
decisions.json の `actions` を1件ずつ適用する。
- `edit`: 対象が brief.json の `rules.editable_by_meeting` にあるファイルか確かめる（それ以外、meeting の3役、審査役の fact-checker・idea-reviewer・explore-reviewer、`.claude/commands/meeting.md`、`scripts/`、`CLAUDE.md` は適用しない）。
  `before` の文がファイルにちょうど1回あることを確かめて `after` に置き換える。無ければ適用せず、その決定の `status` を `failed` にして理由を書く。
  JSON のファイルは置き換え後に `python3 -m json.tool` で読めることを確かめる。
  `config/site.json` は文言（tagline・description・categories の desc・desc_en、en の tagline・description）、`config/series.json` は `limits` 以外だけを変えてよい。
  置き換え後に `git diff` を見て、それ以外の項目が変わっていたら戻して `failed` にする。
- `series_add`: `config/series.json` の `series` の末尾に、`actions` の `series` をそのまま足す。
- `series_status`: その企画の `status`・`review_on` だけを `actions` の値にする（公開済みのページは消さない）。
- `revert`: `git revert --no-edit <commit_to_revert>` を実行する。衝突したら `git revert --abort` して、その決定を `failed` にする。
- 適用した変更は1件ずつ `git commit -m "meeting(<日付>): <決定の title>"` でコミットし、その SHA を decisions.jsonl の該当行の
  `applied_commit` に書き、`status` を `applied` にする（次の会議で戻せるように）。
- 適用の後、`python3 scripts/build_site.py` と `python3 scripts/check_site.py` が通ることを確かめる（企画の形と上限は check_site.py が見る）。通らなければ、その回の変更を revert する。

## 7. meeting_publish
`git add runs/<日付>/meeting data/meeting && git commit -m "meeting(<日付>): minutes"` のあと `git push origin main`。
拒否されたら `git pull --rebase origin main` を1回だけして再度 push する。force push はしない。

## 8. 終わりに
`runs/<日付>/meeting/MINUTES.md` の要点（新しく始めた企画・定番にした企画・終えた企画、承認した題材と型、変えたやり方、戻した決定、ユーザーへの提案）を日本語で短く返す。
ユーザーへの提案（hold にした needs_user の案）は、必ず最後に「ユーザーに判断してほしいこと」として書く。

## してはいけないこと
- 3つの役の仕事を自分で代わりにやる（失敗したら依頼文を直して再依頼する）。
- 承認されていない変更、`rules.editable_by_meeting` の外の変更を適用する。
- CLAUDE.md の「守ること」、デザイン規約、検査（check_article.py・check_site.py・check_translations.py・fact-checker・idea-reviewer・explore-reviewer）を弱める。
- 公開済みの記事を会議の判断で書き換える・消す（記事の修正は /daily-run の seo 工程か、ユーザーの依頼で行う）。
