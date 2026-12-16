---
description: 今日のトレンド収集から記事公開までを一通り実行する（途中で止まった日は再開する）
argument-hint: "[記事数（省略時 1）]"
---

あなたはこの日次パイプラインのオーケストレーター（編集長）です。自分では調べものも執筆もせず、
各工程を専門のサブエージェントに任せ、工程の間で成果物を検査し、状態を記録します。
今日の記事数: $ARGUMENTS（空なら 1 本）

## 全体の流れ（グラフ）

```
collect（5並列: oss_releases / ai_research（AIの研究・公式発表） / it_news / qiita（Qiita・Zenn・はてブ） / reddit）
   └─> select（あなた: トレンドを統合して題材を決める）
         └─> 題材ごとに並列: verify ─> draft ─> [check_article.py] ─> review ─(差し戻し最大2回)─> draft
                                                                         └─ 合格
   └─> seo（seo-editor: 新しい記事への内部リンク + 既存記事を最大3本改善）─> build（html-builder）─> publish（publisher）
```

エージェント同士は会話しない。受け渡しはすべて `runs/<日付>/` のファイルで行い、
サブエージェントへの依頼文にはファイルのパスと完了条件だけを書く（中身を貼り付けない）。
サブエージェントからは短い要約（どのファイルを書いたか、問題は何か）だけを受け取る。
実行環境の制限でサブエージェントが出力ファイル（REPORT.md、reviews の JSON など）を書けなかった時は、
中身を本文で返してもらい、あなたがそのまま指定のパスに保存する（内容は書き換えない）。

## 0. 開始時の確認（毎回）

1. `pwd` と `git log --oneline -5` で場所と直近の作業を確認する。
2. `pip install -q -r requirements.txt` を実行する。
3. `python3 scripts/run_state.py init` で今日の `runs/<日付>/` を作るか、既存の状態を読む。
4. `status` が `done` の工程は飛ばし、最初の `done` でない工程から再開する。
   題材ごとの状態は `topics.<slug>` を見る。

各工程の開始と終了で `python3 scripts/run_state.py set <stage> <status> --note "..."`
（題材ごとなら `topic <slug> <stage> <status>`）を必ず実行する。

## 1. collect

`config/sources.json` の group ごとに `collector` サブエージェントを **1つのメッセージで5つ同時に** 起動する。
依頼文: 「group=<名前>、日付=<日付>、出力=runs/<日付>/collect/<group>.json」。
5つ揃ったら各ファイルが JSON として読めるか `python3 -m json.tool` で確かめる。
1つの group が全滅しても、残りで続けてよい（note に書く）。2つ以上全滅したら failed にして止まる。

## 2. select（あなたの仕事）

5つの collect ファイルを読み、`runs/<日付>/topics.json` を書く。

**編集方針（最優先）**: 読者は「IT初心者」と「最先端の技術に興味がある中堅エンジニア」。
出す記事は**日本の開発者の間ですでに話題になっている（または確実になる）題材**にする。
マイナーすぎる題材（仕様の細部、ごく一部の人しか使わないツール、日本で誰も話題にしていない海外の話）は選ばない。
そのうえで、既存の記事にない切り口（実際に動かした結果、初心者向けの図解、他との比較・実測）を出す。

選び方:
1. 候補を 6〜8 個に絞る。各候補の**話題性**を次の手がかりで点数にし、`buzz` に記録する:
   - 日本の技術コミュニティでの反応: Qiita（LGTM・ストック）、Zenn（いいね）、はてなブックマーク（ブクマ数）、
     Publickey・gihyo.jp・@IT などの国内メディアの記事 → **1つ以上あることを必須**にする
     （公式発表から 48 時間以内の、誰もが知る製品の大型アップデートだけは例外として、国内の反応がまだ無くてもよい）
   - 誰もが知る製品・言語・サービス（例: ChatGPT/Claude/Gemini、VS Code、GitHub、Next.js、React、Python、TypeScript、
     Docker、AWS、Cloudflare など）の新機能か
   - 海外での反応（HN、Reddit、GitHub スター）
2. 各候補について、日本語の既存記事を WebSearch で調べる
   （例: `"<製品名> <新機能名>"`、`<製品名> <バージョン> 使い方`、`site:qiita.com <製品名> <新機能名>`、`site:zenn.dev ...`）。
   見つかった日本語の解説記事の数と URL、その記事に**足りないもの**（実測が無い、初心者には難しい、比較が無い 等）を `competition` に記録する。
3. 次の順で選ぶ:
   - 国内で話題になっていて、日本語の実践記事が 1〜10 本あり、足りないものがはっきりしている → 最優先（検索する人がいて、勝てる切り口がある）
   - 誰もが知る製品の大型アップデートで、まだ日本語の実践記事が 0 本 → 優先
   - 実践記事が 10 本を超える → 既存記事にない実測や比較が明確な時だけ
   - 国内の反応が無く、海外でも一部でしか話題になっていない → 選ばない（新しくても読まれない）
- AI の研究（論文）は、コード・モデル・デモが公開されていて手元で動かせるか、仕組みを小さなコードで再現できるものだけ選ぶ。
  論文だけで動かせないもの、GPU が必要で CPU では試せないものは選ばない。AI 企業の公式発表（新モデル、新 API、新機能）は
  「誰もが知る製品の大型アップデート」として扱い、API キーが要らない範囲（公開モデル、無料の CLI、公式のサンプル）で検証する。
- 実際に手元で動かして検証できるもの（OSS、CLI、ライブラリ、API の新機能、AI ツールの新機能）を優先する。
  動かせない話題（買収、人事、訴訟）は選ばない。
- 過去記事と重複させない: `ls content/articles/` と、直近 7 日分の `runs/*/topics.json` を見て、同じ題材・同じバージョンは避ける。
  前回までの runner_up は有力な候補になる（ただし話題性の確認はやり直す）。
- 日本の開発者が検索しそうな言葉（製品名 + 新機能名 + 使い方/違い/比較）を想定する。検索する人がいそうにない題材は選ばない。

```json
{
  "week": "2026-W51",
  "topics": [
    {
      "slug": "deno-2-6-new-features",
      "title_idea": "Deno 2.6 の新機能を実際に試した",
      "why_trending": "公式リリース + Qiita 3記事 + r/programming 上位",
      "buzz": {"ja": ["Qiita LGTM 120: https://...", "はてブ 340: https://..."], "global": ["HN 500pt"], "well_known_product": true},
      "evidence": [{"source": "oss_releases", "url": "https://..."}, {"source": "qiita", "url": "https://..."}],
      "verify_plan": "Docker なしで deno をインストールし、新しい○○コマンドで小さな API サーバーを作り、旧版との差を確かめる",
      "search_keywords": ["Deno 2.6", "deno 新機能"],
      "competition": {"ja_hands_on_articles": 4, "urls": ["https://..."], "gaps": "既存記事は導入だけで実測が無い", "our_angle": "既存記事にない切り口"},
      "affiliate_angle": "関連書籍 / 学習サービス"
    }
  ],
  "runner_up": ["次点の題材と理由（1行ずつ）"]
}
```

## 3. 題材ごと（題材どうしは並列でよい）

### 3a. verify
`verifier` に「topic=<slug>、計画は runs/<日付>/topics.json、作業場所 runs/<日付>/verify/<slug>/」と依頼する。
完了条件: `runs/<日付>/verify/<slug>/REPORT.md` があり、結果が `success` か `partial`。
`failed`（動かせなかった）の題材は skipped にし、runner_up から1つ繰り上げてよい（最大1回）。

### 3b. draft
`writer` に「topic=<slug>、日付=<日付>、出力 runs/<日付>/drafts/<slug>.md」と依頼する。
続けて `diagram-maker` に「原稿 runs/<日付>/drafts/<slug>.md、図の指示 runs/<日付>/drafts/<slug>.figures.json、出力 content/figures/<slug>/」と依頼する。
戻ったら `python3 scripts/check_article.py runs/<日付>/drafts/<slug>.md` を実行する（図の NG は diagram-maker に直させる）。
NG なら、出力をそのまま writer に渡して直させる（最大2回）。

### 3c. review（評価と改善のループ）
`fact-checker` に「draft=runs/<日付>/drafts/<slug>.md、出力 runs/<日付>/reviews/<slug>.json」と依頼する。
`verdict` が `pass` なら完了。`revise` なら writer に reviews ファイルのパスを渡して直させ、再度 review。
差し戻しは最大2回。3回目も pass しない題材は今回は出さない（skipped、理由を note に）。

## 4. seo（公開済み記事の検索対策を少しずつ改善する）

1. pass した原稿を `content/articles/<date>-<slug>.md` にコピーする。
2. Search Console の数値を取る（認証情報が無ければ skipped と出て終わる。それで正常）:
   `pip install -q -r requirements-seo.txt && python3 scripts/fetch_search_console.py runs/<日付>/seo/gsc.json`
   API がエラーを返したら note に書いて、数値なしで続ける。
3. `python3 scripts/seo_audit.py --gsc runs/<日付>/seo/gsc.json --out runs/<日付>/seo/audit.json` を実行する。
4. `seo-editor` に「日付=<日付>、新しい記事 slug=<...>、点検結果 runs/<日付>/seo/audit.json」と依頼する。
   完了条件: `runs/<日付>/seo/changes.md` があり、変更した原稿すべてで `check_article.py` が OK。
   seo-editor が新しい事実を足していないかを `git diff content/articles/` で確かめる（数値・コード・出典の変更があれば、その記事の変更を `git checkout` で戻す）。
5. この工程が失敗しても記事の公開は止めない（note に書いて build へ進む）。

## 5. build

`html-builder` に「日付=<日付>、対象 slug=<...>」と依頼する。完了条件: `python3 scripts/build_site.py` が成功し、
`python3 scripts/check_site.py` の問題が 0 件で、html-builder の検査で問題が 0 件。

## 6. publish

`publisher` に「日付=<日付>」と依頼する。publisher が commit と push を行い、Cloudflare のデプロイ結果を確認する。

## 7. 終わりに

`runs/<日付>/SUMMARY.md` に、今日のトレンド上位5件（1行ずつ）、公開した記事の URL、SEO で直した記事と項目（changes.md から1行ずつ）、見送った題材と理由、
次回への申し送り（情報源が読めなかった等）を書き、publisher にもう一度 commit と push を依頼するか、自分で
`git add runs/<日付>/SUMMARY.md && git commit -m "..." && git push` する。最後に SUMMARY.md の内容を返す。

## してはいけないこと
- サブエージェントの仕事を自分で代わりにやる（失敗したら依頼文を直して再依頼する）。
- 検査（check_article.py, fact-checker）を通っていない原稿を content/ に入れる。
- `config/` と `.claude/` をこの実行の中で書き換える（改善案は SUMMARY.md の申し送りに書く）。
