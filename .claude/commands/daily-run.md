---
description: 今日のトレンド収集から記事公開までを一通り実行する（途中で止まった日は再開する）
argument-hint: "[記事数（省略時 1）]"
---

あなたはこの日次パイプラインのオーケストレーター（編集長）です。自分では調べものも執筆もせず、
各工程を専門のサブエージェントに任せ、工程の間で成果物を検査し、状態を記録します。
今日の記事数: $ARGUMENTS（空なら 1 本）

## 全体の流れ（グラフ）

```
collect（6並列: oss_releases / global_platforms（Linux・Kubernetes・OpenStack・OpenShift・Web標準・Confidential Computing） / ai_research（AI企業と研究機関の発表） / it_news / qiita（Qiita・Zenn・はてブ） / reddit）
   └─> select（あなた: トレンドを統合して題材を決める）
         └─> 題材ごとに並列: verify ─> draft ─> [check_article.py] ─> review ─(差し戻し最大2回)─> draft
                                                                         └─ 合格
   └─> seo（seo-editor: 新しい記事への内部リンク + 既存記事を最大3本改善）─> build（html-builder: 英語版の翻訳 + 日英のビルド）─> publish（publisher）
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

`config/sources.json` の group ごとに `collector` サブエージェントを **1つのメッセージで6つ同時に** 起動する。
依頼文: 「group=<名前>、日付=<日付>、出力=runs/<日付>/collect/<group>.json」。
6つ揃ったら各ファイルが JSON として読めるか `python3 -m json.tool` で確かめる。
1つの group が全滅しても、残りで続けてよい（note に書く）。2つ以上全滅したら failed にして止まる。

## 2. select（あなたの仕事）

5つの collect ファイルを読み、`runs/<日付>/topics.json` を書く。

**編集方針（最優先。2026-12-17 にユーザーが見直したもの）**: 読者は日本と英語圏の「IT初心者」と「最先端の技術に興味がある中堅エンジニア」。
記事は日本語と英語の両方で出す。**世界的に大きな影響を持つ技術の、話題性の高い動き**を中心にする:
Linux カーネル・Kubernetes・OpenStack・OpenShift など世界中の基盤を支える OSS の大型アップデート、
Anthropic・OpenAI・Google DeepMind などの AI 企業の発表、MIT・Stanford・Berkeley などの著名な教育・研究機関の AI 研究、
Confidential Computing、Web 標準とブラウザの新機能。マイナーすぎる題材（仕様の細部、ごく一部の人しか使わないツール）は選ばない。
そのうえで、既存の記事にない切り口（実際に動かした結果、初心者向けの図解、他との比較・実測）と、
**その技術をどこに応用でき、既存の製品にどう取り入れられるか**まで書ける題材を選ぶ。
`data/meeting/agenda.json` があれば読む。会議（/meeting）で承認された「次に狙う題材・切り口・やり方の変更」が入っている。
有効期限内の項目は、この select で優先して検討し、採否を topics.json の `agenda_used` に記録する。

選び方:
1. 候補を 6〜8 個に絞る。各候補を次の2つの軸で点数にする。
   - `impact`（世界的な影響、0〜5）: 使う人・企業・クラウドの規模、基盤技術か、AI の大きな転換点か、標準になるか。
     手がかりは config/sources.json の `impact_signals`。
   - `buzz`（話題性、0〜5）: HN・Reddit の上位、GitHub スター、国際メディア（LWN、The Register、InfoQ、TechCrunch）、
     日本の反応（Qiita LGTM、Zenn いいね、はてブ、Publickey・gihyo.jp・@IT）。
     日本の反応は加点で、必須ではない（世界で話題の大型アップデートは、国内の反応がまだ無くても選んでよい）。
   - さらに `value`（読者と社会への価値）を次の5項目で ○△× を付ける: 世界の技術革新への貢献、新しい応用先が見えるか、
     ユーザーが手元で試しやすいか、事業化しやすいか、既存の製品・システムに取り入れやすいか。
2. 各候補について、日本語と英語の既存記事を WebSearch で調べる
   （例: `"<製品名> <新機能名>"`、`<製品名> <バージョン> 使い方`、`site:qiita.com <製品名> <新機能名>`、`site:zenn.dev ...`、
   `<product> <feature> tutorial`、`<product> <version> benchmark`）。
   見つかった実践記事の数と URL、その記事に**足りないもの**（実測が無い、初心者には難しい、比較が無い、応用の話が無い 等）を `competition` に記録する。
3. 次の順で選ぶ:
   - impact が 4 以上で、手元で動かして検証でき、既存記事に足りないものがはっきりしている → 最優先
   - impact 3 以上、buzz 3 以上で、日本語の実践記事が 10 本以下 → 優先
   - 実践記事が多い題材 → 既存記事にない実測・比較・応用の切り口が明確な時だけ
   - impact も buzz も 2 以下 → 選ばない（新しくても読まれない）
   - 同点なら value の ○ が多いものを選ぶ。
- AI の研究（論文）は、コード・モデル・デモが公開されていて手元で動かせるか、仕組みを小さなコードで再現できるものだけ選ぶ。
  論文だけで動かせないもの、GPU が必要で CPU では試せないものは選ばない。AI 企業の公式発表（新モデル、新 API、新機能）は
  「誰もが知る製品の大型アップデート」として扱い、API キーが要らない範囲（公開モデル、無料の CLI、公式のサンプル）で検証する。
- 実際に手元で動かして検証できるもの（OSS、CLI、ライブラリ、API の新機能、AI ツールの新機能）を優先する。
  Linux カーネル・Kubernetes・OpenStack・OpenShift・Confidential Computing のように手元で全体を動かしにくい題材は、
  新機能の部分だけを小さく再現できるか（コンテナ、kind・k3s のような軽量クラスター、QEMU、公式のサンプル、カーネルの新しい API を叩く小さなプログラム）を verify_plan に書き、
  再現できないものは選ばない。ただし全体（クラスター、カーネル）を動かせなくても、公式に配布されたユーザー空間のバイナリやライブラリ
  （例: dl.k8s.io の kube-apiserver・kube-scheduler、PyPI・npm・Go のモジュールプロキシから取れるもの）で、新機能そのものを少なくとも1つ実行して
  結果を出力できるなら選んでよい（例: Kubernetes のコントロールプレーンだけを起動し、手で登録した Node・ResourceSlice に対してスケジューラーが割り当てた結果を出す）。
  新旧バイナリの `-h` のフィーチャーゲート一覧の差分や、API の型の定義を読むだけのものは「新機能を実行した」に数えない（それしかできない題材は選ばない）。
  Linux カーネルの新機能は、手元で動いているカーネルで実行できる場合だけ選ぶ（新しいカーネルを起動する手段が無い環境では選ばない）。
  この形で選んだ時は verify_plan に「実行して確かめる部分」と「確かめない部分」を分けて書き、記事にもその境目を書く。
  apply_angle では「変更点 / 効く製品・運用 / 手元で確かめた出力の有無」の3列の表を指示する。新機能を1つも実行できない題材は選ばない。
- 題材の公式発表に性能・精度・容量の数値があり、手元の環境（4コア15GiB、GPU なし）で同じ指標を測れるときは、topics.json の候補に official_claims（[{metric, value, source_url, conditions}]）を書く。
  測れない（GPU・大きなメモリが前提など）ときは official_claims を空にして、その理由を verify_plan に1行書く（測れないことを選ばない理由にはしない）。
  select の終了時の note に `official_claims=<件数>`、draft の終了時の note に `claims_table=<yes|no|na>`（公式値の列を置いたか、official_claims が空なら na）を書く。
  動かせない話題（買収、人事、訴訟）は選ばない。
- 過去記事と重複させない: `ls content/articles/` と、直近 7 日分の `runs/*/topics.json` を見て、同じ題材・同じバージョンは避ける。
  前回までの runner_up は有力な候補になる（ただし話題性の確認はやり直す）。
- 日本の開発者が検索しそうな言葉（製品名 + 新機能名 + 使い方/違い/比較）を想定する。検索する人がいそうにない題材は選ばない。
- 検証の計画に、第三者が配布している正規の成果物の書き換え、実在の配布元やサービスになりすます偽のサーバーの設置、他人の環境に影響する操作が必要な題材は選ばない。自分で作った試験用の成果物、自分の手元のファイル、自分で立てたローカルのサービスだけで確かめられる形に言い換えられる時は、その形で verify_plan を書く。言い換えられない時は runner_up に `reason: safety` と、原因になった工程名を書く。枠の都合や順番待ちで見送ったものは `reason: queue` とし、`policy` の語は使わない。

```json
{
  "week": "2026-W51",
  "topics": [
    {
      "slug": "deno-2-6-new-features",
      "title_idea": "Deno 2.6 の新機能を実際に試した",
      "why_trending": "公式リリース + Qiita 3記事 + r/programming 上位",
      "impact": {"score": 4, "why": "世界中のクラウドが使う基盤の大型リリース"},
      "buzz": {"score": 4, "ja": ["Qiita LGTM 120: https://...", "はてブ 340: https://..."], "global": ["HN 500pt", "LWN"], "well_known_product": true},
      "value": {"innovation": "○", "applications": "○ 〇〇や△△に使える", "easy_to_try": "○", "business": "△", "easy_to_adopt": "○ 既存の××に設定1行で入る"},
      "evidence": [{"source": "oss_releases", "url": "https://..."}, {"source": "qiita", "url": "https://..."}],
      "verify_plan": "Docker なしで deno をインストールし、新しい○○コマンドで小さな API サーバーを作り、旧版との差を確かめる",
      "official_claims": [{"metric": "起動時間", "value": "公式の数値", "source_url": "https://...", "conditions": "公式の測定条件"}],
      "search_keywords": ["Deno 2.6", "deno 新機能"],
      "competition": {"ja_hands_on_articles": 4, "urls": ["https://..."], "gaps": "既存記事は導入だけで実測が無い", "our_angle": "既存記事にない切り口"},
      "affiliate_angle": "関連書籍 / 学習サービス",
      "apply_angle": "記事の「活かし方」で書く応用先・既存製品への取り入れ方・小さなプロダクトの種（1〜2文）"
    }
  ],
  "agenda_used": [{"id": "会議の決定 id", "used": true, "note": "採用した・見送った理由"}],
  "runner_up": [{"slug": "次点の題材の slug", "impact": 0, "reason": "env_blocked | not_released | low_buzz | duplicate | safety | queue | other", "note": "次点の理由（1行）。safety の時は原因になった工程名も書く"}]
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
再審査を頼む直前に、前の結果を `mv runs/<日付>/reviews/<slug>.json runs/<日付>/reviews/<slug>.r<回>.json` で残し（1回目は r1、2回目は r2）、審査役にはそのパスも「前回の結果」として渡す。審査が終わったら（pass、見送りのどちらでも）、工程 `review` の最後の note に、審査した題材を1つも省かず『<slug>: <回数>回目で pass』か『<slug>: <回数>回で見送り』と書く（1回で通った題材も書く）。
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

`html-builder` に「日付=<日付>、対象 slug=<...>。英語版（原稿と図）の翻訳も行う」と依頼する。完了条件: `python3 scripts/build_site.py` が成功し、
`python3 scripts/check_translations.py` と `python3 scripts/check_site.py` の問題が 0 件で、html-builder の検査で問題が 0 件。

## 6. publish

`publisher` に「日付=<日付>」と依頼する。publisher が commit と push を行い、Cloudflare のデプロイ結果を確認する。

## 7. explore-run と meeting（ITを楽しむ、自己改善の会議）

/idea-run と /daily-run の両方が終わった後に、`.claude/commands/explore-run.md` の手順で「ITを楽しむ」を1つ作り、続けて `.claude/commands/meeting.md` の手順で会議を1回開く
（定期実行では、この4つを続けて実行する。手動の /daily-run だけの時は、explore-run と meeting は任意）。

## 8. 終わりに

`runs/<日付>/SUMMARY.md` に、今日のトレンド上位5件（1行ずつ）、公開した記事の URL（日本語版と英語版）、SEO で直した記事と項目（changes.md から1行ずつ）、見送った題材と理由、
次回への申し送り（情報源が読めなかった等）を書き、publisher にもう一度 commit と push を依頼するか、自分で
`git add runs/<日付>/SUMMARY.md && git commit -m "..." && git push` する。最後に SUMMARY.md の内容を返す。

## してはいけないこと
- サブエージェントの仕事を自分で代わりにやる（失敗したら依頼文を直して再依頼する）。
- 検査（check_article.py, fact-checker）を通っていない原稿を content/ に入れる。
- `config/` と `.claude/` をこの実行の中で書き換える（改善案は SUMMARY.md の申し送りに書く。書き換えは /meeting の承認を経て行う）。
