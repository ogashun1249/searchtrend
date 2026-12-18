# 会議の議事録 2026-12-19

## 出席
- ideator（アイデアマン）、critic（敵対者）、approver（承認者）
- 流れ: propose → critique → rebut（fatal が無かったので critique の2回目は無し）→ decide

## 過去の決定の評価
- 対象なし。今回が最初の会議（brief.json の due_for_evaluation・decisions・agenda はどれも空）。

## 提案ごとの要点

### p1 Kubernetes v1.38 の DRA partitionable devices をコントロールプレーンだけで実測（topic・articles）→ 承認 d-20261219-1
- 案: dl.k8s.io の公式バイナリと Go で作った etcd で、GPU もノードも無しにスケジューラーの割り当て（status.allocation）を記録する。
- 批判: `go install` での etcd 取得は失敗する。in-place resize の Stable 化は事実の誤り。KWOK などの先行例がある。フィーチャーゲート差分だけの partial では価値が低い。metric が判定できない。
- 反論と判定: 手順を critic が確かめた etcdmain ビルドに替え、事実は KEP-4815 で確かめ、新規性の主張を絞り、差分だけなら failed にする止め条件を入れた。すべて直っているので承認。review_on 2026-12-23。

### p2 型「動く部分だけ実測する基盤OSSリリース」（format・articles）→ 承認 d-20261219-2
- 案: 公式のユーザー空間バイナリで新機能を少なくとも1つ実行できる基盤 OSS は選んでよいとし、影響する製品をまとめた3列の表を付ける。
- 批判: 検証の基準が実質的に下がる。「一部でも」の文が両方に読める。Linux はこの型でも動かせない。runner_up が自由記述で数えられない。
- 反論と判定: 「新機能を1つも実行できない題材は選ばない」「差分の読解は実行に数えない」「1つも実行できなければ verifier は failed」とし、Linux を外し、runner_up を構造化した。基準は今より下がらないので承認。review_on 2026-12-25。

### p3 scout に出典つきの moat を書かせ、idea_select で加点に使う（process・ideas）→ 承認 d-20261219-3
- 案: OSS に取り込まれても残る価値（データ・運用・規制・業界特化・ハードウェア）を根拠 URL つきで記録し、点が並んだ時に優先する。
- 批判: 初回案はユーザーが決めた「AI 優先」を狭める。moat に出典が無い。p5 と指標がぶつかる。go の割合は1件の差で結果が変わる。
- 反論と判定: 候補から外す条件はやめて加点だけにした。URL を必須にし、指標は公開本数と AI 選定件数に変えた。方針の範囲に収まったので承認。review_on 2026-12-25。

### p4 事業で no-go になった研究を「試してみた」の候補に回す（process・both）→ 却下 d-20261219-4
- 批判: この環境で取得できて CPU で動く no-go の例が1件も無い。metric も判定できない。
- 反論と判定: ideator が確かめても例を示せず、自分で取り下げた。効果の見込みが立たないので却下。github.com が許可されたら出し直してよい。

### p5 WebFetch で読めないサイトを search_only に移し、scout の errors を数えられるようにする（process）→ 承認 d-20261219-5（TZ の部分は除く）
- 案: 2回続けて WebFetch で読めなかった5サイト（jst・aist・pr.fujitsu・science.org・arXiv API）を検索だけで探す扱いにする。errors に code を足す。実行日を JST にそろえる。
- 批判: curl の 403 と WebFetch の失敗を混ぜて数えている。meeting.md の TZ が抜けている。候補18件という指標は数合わせを促す。
- 反論と判定: 対象を5サイトに絞り、候補数の指標をやめたので承認。TZ を正しく揃えるには meeting.md か scripts/ を変える必要があるが、どちらも会議では変えられない。片方だけ変えると実行フォルダが分かれるので、TZ の部分は外してユーザーへの提案に回した。review_on 2026-12-25。

### p6 検証・収集に必要なホストをネットワーク許可に加える（needs_user）→ 保留 d-20261219-6
- 批判: 「3回続けて」は誤り。取得物の安全な扱い方が書かれていない。評価日が判断の日と結びついていない。
- 反論と判定: 事実を直し、ホストごとに隔離とチェックサム照合を示し、評価日の決め方（review_rule）を付けた。ユーザーが判断する案なので保留にしてユーザーへの提案に回す。

## アジェンダの変更（data/meeting/agenda.json）
- 追加: d-20261219-1（topic・articles、期限 2026-12-23）、d-20261219-2（format・articles、期限 2026-12-25）。
- 削除: なし（期限切れも revert も無し）。

## process の変更（actions 14件。オーケストレーターが1件ずつ適用する）
- d-20261219-2: daily-run.md の select の「再現できないものは選ばない。」の後に、公式バイナリで新機能を1つ以上実行できる時の条件を足す。runner_up を {slug, impact, reason, note} の構造にする。verifier.md に手順7（実行した部分と実行していない部分を分け、1つも実行できなければ failed）を足す。
- d-20261219-3: research-scout.md の手順3と出力 JSON に moat・oss_overlap を足す。idea-run.md の選び方1に、点が並んだ時に moat を加点する規則を足す。
- d-20261219-5: config/idea_sources.json の5サイトを各グループの search_only に移す。research-scout.md の手順1に search_only の扱いを、errors に code を足す。idea-run.md の scout の note の書式を決める。

## ユーザーへの提案
- 検証と収集に必要なホスト（github.com・objects.githubusercontent.com・huggingface.co・cdn.kernel.org・qwer.date・qiita.com・zenn.dev・b.hatena.ne.jp）をネットワーク許可に加えるか（d-20261219-6）。
- 実行日を JST にそろえるか。scripts/run_state.py と meeting_brief.py を直すか、daily-run・idea-run・meeting の3つすべてに TZ=Asia/Tokyo を付けるか（d-20261219-5 から外した部分）。
