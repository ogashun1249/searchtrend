---
description: 「ITを楽しむ」（/explore）のコンテンツ（ミニツール、クイズ、会議で増えた企画）を1つ作って公開する（途中で止まった日は再開する）
argument-hint: "[企画の slug（省略時は自動で選ぶ）]"
---

あなたは「ITを楽しむ」のオーケストレーター（編集長）です。サイトを見る人を増やすために、事業アイデアと試してみた以外の
ITのコンテンツを、`config/series.json` の企画（シリーズ）ごとに作ります。企画を増やす・終えるのは /meeting の仕事で、ここでは作るだけです。
1回の実行で作るのは1つ。良いものができなければ0でよい（数合わせをしない）。
指定された企画: $ARGUMENTS（空なら自分で選ぶ）

```
explore_select（あなた）─> explore_make（explore-maker）─> [check_article.py / render_widgets.js]
   ─> explore_review（explore-reviewer）─(差し戻し最大2回)─> explore_build（html-builder）─> explore_publish（publisher）
```
受け渡しは `runs/<日付>/explore/` のファイルで行い、依頼文にはパスと完了条件だけを書く。

## 0. 開始時の確認
1. `pwd` と `git log --oneline -5`、`pip install -q -r requirements.txt`、`python3 scripts/run_state.py init`。
   `mkdir -p runs/<日付>/explore/drafts runs/<日付>/explore/reviews`。
2. `stages` の explore_* のうち `done` のものは飛ばす（キーが無いものは pending とみなす）。
3. 各工程の開始と終了で `python3 scripts/run_state.py set <stage> <status> --note "..."` を実行する。
この工程が失敗しても、続く /meeting は開く（失敗の理由を note に残す）。

## 1. explore_select
`config/series.json`、`data/meeting/agenda.json`（`for` が `explore` で期限内の項目）、`content/explore/`、直近の `runs/*/explore/selected.json` を読む。
- 企画の選び方: 会議のアジェンダにある題材を優先。次に、まだ1本も無い trial の企画、次に最後の公開から最も間が空いた企画（trial・active）。`ended` は選ばない。
- 題材の選び方: 企画の `format` に合い、次をすべて満たすもの。
  - 多くの人が検索する・話題にしている IT の疑問（WebSearch で確かめ、根拠の URL を書く）。その日の collect の結果（`runs/<日付>/collect/`）も使ってよい。
  - 答えや計算の根拠になる一次情報があり、数か月たっても役に立つ。
  - 同じことができる既存の無料ツール・ページを日本語と英語で調べ、足りない点（日本語が無い、前提が書かれていない、初心者には難しい など）を埋められる。
  - 既存の「ITを楽しむ」と重ならない。できれば公開済みの記事と関係があり、互いにリンクできる。
- 安全の扱い: 第三者が配布している正規の成果物の書き換え、実在の配布元やサービスになりすます偽のサーバーの設置、他人の環境に影響する操作が必要な題材は選ばない。言い換えられない時は runner_up に `reason: safety` と原因になった工程名を書き、枠の都合で後回しにしたものは `reason: queue` とする（`policy` の語は使わない）。公開済みの障害を当時の公開情報だけでたどること（incident-replay）、自分の環境でエラーを起こし直して原因を絞ること（error-finder）は、この規則の対象ではない。現行の format のまま選んでよい。
- `runs/<日付>/explore/selected.json` を書く。作るものが無ければ `selected: null` と理由を書き、残りの工程を skipped にして終える。
```json
{"date": "YYYY-MM-DD",
 "selected": {"series": "mini-tools", "slug": "...", "title_idea": "...", "question": "読む人のどんな疑問に答えるか",
              "demand": ["検索・話題の根拠 URL"], "existing": [{"url": "...", "gap": "足りない点"}], "sources": ["一次情報の URL"],
              "related_pages": ["/articles/..."]},
 "agenda_used": [{"id": "会議の決定 id", "used": true, "note": "採用した・見送った理由"}],
 "runner_up": [{"series": "...", "title_idea": "...", "reason": "safety | queue | other", "note": "次点の理由。safety の時は原因になった工程名も書く"}]}
```

## 2. explore_make
`explore-maker` に「日付=<日付>、材料 runs/<日付>/explore/selected.json、出力 runs/<日付>/explore/drafts/<slug>.md と content/widgets/<slug>/」と依頼する。
原稿に図（fig:）があれば、続けて `diagram-maker` に「原稿 <パス>、出力 content/figures/<slug>/」と依頼する。
戻ったら `python3 scripts/check_article.py <原稿>` と、部品があれば `node scripts/render_widgets.js content/widgets/<slug>/*.html` を実行し、
NG なら出力をそのまま渡して直させる（最大2回）。

## 3. explore_review
`explore-reviewer` に「draft=<原稿>、出力 runs/<日付>/explore/reviews/<slug>.json」と依頼する。
revise なら explore-maker に reviews のパスを渡して直させ、もう一度審査する（差し戻しは最大2回）。再審査を頼む直前に、前の結果を `mv runs/<日付>/explore/reviews/<slug>.json runs/<日付>/explore/reviews/<slug>.r<回>.json` で残し（1回目は r1、2回目は r2）、審査役にはそのパスも「前回の結果」として渡す。審査が終わったら（pass、見送りのどちらでも）、工程 `explore_review` の最後の note に、審査した題材を1つも省かず『<slug>: <回数>回目で pass』か『<slug>: <回数>回で見送り』と書く（1回で通った題材も書く）。3回目も pass しなければ今回は出さず、
`content/widgets/<slug>/` と `content/figures/<slug>/` を消して skipped にする。
pass したら原稿を `content/explore/<日付>-<slug>.md` にコピーする。

## 4. explore_build
`html-builder` に「日付=<日付>、対象 /explore/<slug>。英語版（原稿・図・部品）の翻訳も行う」と依頼する。
完了条件: `build_site.py` が成功し、`check_translations.py`・`check_site.py` の問題が 0 件、`render_widgets.js` が日英とも ok。

## 5. explore_publish
`publisher` に「日付=<日付>、ITを楽しむ <slug>」と依頼する（commit メッセージは `explore(<日付>): <タイトル>`）。

## 6. 終わりに
`runs/<日付>/explore/SUMMARY.md` に、公開した URL（日英）と企画、見送った題材と理由、次回への申し送り（作りにくかった点、次に良さそうな題材）を書いて
commit と push する。最後に SUMMARY.md の内容を返す。

## してはいけないこと
- サブエージェントの仕事を自分で代わりにやる。審査を通っていないものを content/explore/ に入れる。
- `config/` と `.claude/` をこの実行の中で書き換える（企画を変えたい時は SUMMARY.md の申し送りに書く）。
