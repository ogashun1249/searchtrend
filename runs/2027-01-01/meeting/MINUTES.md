# 会議の議事録 2027-01-01

出席: アイデアマン（ideator）・敵対者（critic）・承認者（approver）。提案 6 件（2巡）、承認 3・却下 1・保留 2。

## 1. 過去の決定の評価

- **d-20261225-5（Rust 1.101 の #[optimize] 実測）: keep**。今日 /articles/rust-1-101-function-opt-level を日英で公開し、verify に x86_64 と wasm32 の両方の実出力がある。審査が3回（metric は「ファイル数2以下」）だけ未達だが、主目的は満たしたので keep とし、題材型なので kept にして agenda から外す。
- **d-20261227-3（3分クイズ 2本目・Confidential Computing）: keep**。/explore/confidential-computing-quiz を日英で公開、審査は1回目で pass、正解の誤りの must は0件。kept にして agenda から外す。
- **d-20261231-1（Ansible Galaxy の改ざん検知）: revert（closed）**。改ざんを模擬する工程を含むため 2027-01-01 の実行では着手されず（topics.json の agenda_used / runner_up、reason: policy）。承認時の verify_plan のままでは次の回も着手できないので延長せず closed にし、模擬サーバーを立てない形に書き直した d-20270101-1 に引き継ぐ。
- 企画（series）の評価対象は今回なし（4件とも due: false、review_on は 01-05〜01-08）。`can_add = 0`（trial 4 件で max_trial）のため series の新規提案も無し。

## 2. 提案ごとの判定

- **p1 → d-20270101-1（topic / articles）: 承認**。案=Ansible Galaxy の題材を「照合相手の分類」に絞り、模擬サーバーを立てず読み取りだけの確認と自作コレクションで作り直す。批判=「復帰した」に一次情報が無い、metric の手順 e が how に無い、expires 01-05 と metric 01-07 の食い違い（いずれも major、fatal なし）。反論=実行可能性は critic 自身が現物（ansible-core 2.22.1、v3 API、signatures=[]）で確認。判定=critic の3点を条件に全部取り込み（断定の禁止、手順の記号を draft 前に確定、期限を 01-07 に統一）、安全面の見送り理由が解消されているので承認。
- **p2 → d-20270101-2（process / both）: 承認**。案=select の除外条件を「第三者の配布物の書き換え・なりすまし」に限定し、見送り理由を safety / queue に分ける。批判=全 runner_up に safety/queue を求める指標は other・low_buzz の正しい項目を未達に数える、daily-run.md:119 の語の見本に policy が残る、explore-run.md に「## 2. select」が無い。判定=3点とも現物どおりなので、指標を「安全上の見送りがある場合に限り」に限定し、見本の書き換えと実在の節（## 1. explore_select）への挿入を action に明記して承認。
- **p3 → d-20270101-3（topic / articles）: 却下**。案=MCP stateless 化の応答を最小サーバーで実測。批判=fatal（Python SDK が rc のままという前提が誤り／先行の実測記事と300ホスト調査が5項目中3項目を既に載せている）。反論=SDK 確認を脚注に落とす、は測る相手を自作サーバーだけにしてしまい指摘を強める。判定=2巡目でも fatal が直らず、出典と事実の条件に反するので却下。AI 区分が空いている点の指摘は妥当なので別題材で出し直し可。
- **p4 → d-20270101-4（format / articles）: 保留**。案=まとめに「この結論が変わるとき」を足す＋測り直しの回（needs_user）。批判=詰まりの原因は check_article.py の 5000 ではなく writer.md:133 の 1800〜4500 文字の不遵守（ruby 4988・rust 5000）、削り方が writer.md:131 と重なる、metric (c) が機械判定できない。判定=needs_user のため hold。会議の範囲である writer.md への節の追加も、上の2点が未回答のため今回は入れない。
- **p5 → d-20270101-5（process / both）: 保留**。案=5000 文字の上限に当たる記事への内部リンクをどうするかをユーザーに聞く（3択）。批判=(A) は 12-31 に答えた問いの繰り返し、原因の整理に writer.md の 4500 文字が抜けている、(B) が削る対象は writer.md:131 が既に禁じている。判定=needs_user のため hold。seo-editor.md は変えず、質問に経緯と「本文を 4500 に戻す」を加えてユーザーへ回す。
- **p6 → d-20270101-6（site / both）: 承認（tagline のみ）**。案=tagline と description を日英とも書き換え。批判=en.description は現在 151 文字で check_site.py の上限 160 までの余地が9文字しかなく、4種類を英語で並べると /en/ の全ページが NG、文字数の見積もりも誤り。判定=tagline は日本語 41 文字（full_title 61）・英語 44 文字（full_title 66）で 70 文字の打ち切りに掛からないことを承認者も数え直したので承認。description の書き換えは、英語の文案が無いため次回へ回した。

## 3. アジェンダの変更

- 外した: d-20261225-5（達成）、d-20261227-3（達成）、d-20261231-1（closed）。
- 足した: d-20270101-1（Ansible の書き直し、01-03 の回、expires 01-07）、d-20270101-4 に付随する seo の修正（torrent 記事の updated が date より前の不整合、expires 01-07）。
- 残した: d-20261229-1（FastAPI / 01-05 目安）、d-20261229-2（Cloudflare 2019 / 01-03 目安）、d-20261229-3（SSH publickey / 01-05 目安）。期限切れの項目は無し。

## 4. process の変更内容（オーケストレーターが適用）

- `.claude/commands/daily-run.md`: select の最後に安全上の除外文（第三者の配布物の書き換え・なりすましサーバー・他人の環境への操作は選ばない。言い換えられない時は reason: safety と工程名、順番待ちは queue）を追加し、runner_up の reason の語の見本から policy を外して safety / queue を入れる。
- `.claude/commands/explore-run.md`: 「## 1. explore_select」に同じ除外文と、incident-replay / error-finder は対象外という但し書きを追加。runner_up の見本に reason 項目を追加。
- `data/meeting/agenda.json`: _comment に「reason: safety で着手されなかった項目は、次の会議で書き直すか closed にするかを decisions.jsonl に記録する。期限切れで消えただけの状態を処理済みと扱わない」を追加（承認者が反映済み）。
- `config/site.json`: tagline と en.tagline を差し替え（d-20270101-6）。

## 5. ユーザーへの提案（hold にした needs_user の案）

1. 本文 5000 文字の上限に張り付いた記事（rust 5000・ruby 4988、いずれも URL を除いた後）に内部リンクを足せません。12-31 の「上限は変えない」というご回答を踏まえ、(A) 上限を 5200 に、(B) seo-editor が冗長な1文を削ってよいことにする、(C) writer.md の 1800〜4500 文字を守らせて本文の量を戻す、(D) 何もしない（孤立は別記事からのリンクで解消）のどれにしますか。会議の推しは (C) か (D)。
2. 公開済み記事の結論が古くなった時の測り直しを、新記事1本の代わりの回として認めますか（新記事に加えて別枠 / 当面やらない も含む3択）。
