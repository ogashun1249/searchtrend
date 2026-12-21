# 会議 議事録 2026-12-21

## 出席
- ideator（アイデアマン）、critic（敵対者）、approver（承認者）
- 経過: 提案6件 → 批判（fatal 0、major 4、minor 2）→ 改訂6件（取り下げ0）。fatal が無いため2回目の批判は無し。

## 過去の決定の評価
- 今回の評価対象（brief.json の due_for_evaluation）は0件。
- 参考: d-20261219-1（K8s DRA）は 12-21 に記事が公開され agenda_used に used=true。正式な判定は 2026-12-23。d-20261219-2・3・5 は 2026-12-25、d-20261219-6 はユーザー判断待ち。

## 提案ごとの要点
- p1 TypeScript 7.1.2 を 7.0.2 と並べて zod の src で実測（topic）→ **承認** d-20261221-1
  - 批判: 2.2倍は1リポジトリだけ、公式と同じ対象は取れない、content mapper は alpha、既存の実測記事と同じ型、既存記事で metric が満たせる。
  - 反論: 公式表の幅を書き、対象を npm の zod に替えて別対象と明記、alpha は副次、date>=12-22 を追加。すべて対応したので承認。
- p2 Confidential Computing 初記事、go-sev-guest で最小 TCB を検査（topic）→ **承認** d-20261221-2
  - 批判: 出典がフォーク、上流テストと重なる、正常系が未実行、話題性の根拠なし。
  - 反論: 出典を google/go-sev-guest v0.15.0 に直し、主題を勧告の TCB 値の当て方と限界に変更、AMD-SB-3059 と THN 報道を根拠に追加。未実行は止め条件で補い承認。
- p3 型『公式の数字を手元で再現する』（format）→ **承認** d-20261221-3
  - 批判: d-20261219-2 の表と二重、判定できない metric、GPU 前提の題材で空欄。
  - 反論: 既存の表に列を足して1つに統合、official_claims と stage note で判定可能に、測れない時は空。工程名は daily-run に合わせ draft.note とした。
- p4 writer・idea-writer に用語の一覧化とファイル全文掲載（process）→ **承認** d-20261221-4
  - 批判（minor）: 基準が過小、idea の往復は用語では減らない、5〜15語の目安と衝突。
  - 反論: 基準を4回中3回に直し、idea は用語件数だけで測り、15語超は言い換えで減らす。審査1回目の must の繰り返しに直接効くため承認。
- p5 large の候補に maturity_evidence（process）→ **保留** d-20261221-5
  - 批判: 判定できない指標、how の矛盾、WebFetch の増加。反論で3点とも対応済み。
  - process は2件までで、評価中の d-20261219-3・5 と同じ箇所を変え 12-25 の評価が交ざるため保留。評価後に再提案可。
- p6 html-builder の見た目確認を http サーバーで（process）→ **承認** d-20261221-6
  - 批判（minor）: ideas が手順に無い、note で区別できない、ポート使用中。
  - 反論: ideas と /en/ を追加、決まった書式、使用中は別ポートで他人のプロセスは止めない。規約を確実に守る側の変更なので承認。

## アジェンダの変更（data/meeting/agenda.json）
- 追加: d-20261221-1（TS 7.1 実測、期限 12-25）、d-20261221-2（SEV-SNP 最小 TCB、期限 12-25）、d-20261221-3（公式値の列、期限 12-27）。
- 継続: d-20261219-1（期限 12-23）、d-20261219-2（期限 12-25）。期限切れ・revert による削除は無し。

## process の変更（オーケストレーターが decisions.json の actions を適用）
- d-20261221-3: daily-run.md の select に official_claims と note 書式（official_claims=・claims_table=）、JSON 例に official_claims、writer.md の「結果」に公式値の列。
- d-20261221-4: writer.md に用語の一覧化（<slug>.terms.txt、15語超は言い換え）と手順ファイルの全文掲載・作業ディレクトリ、idea-writer.md に用語の一覧化。
- d-20261221-6: html-builder.md 手順5を http.server（8765、使用中は別ポート）で ja/en・articles/ideas を 1280/390 で撮る手順と結果の書式に置き換え。

## ユーザーへの提案
- （継続、d-20261219-6）github.com・huggingface.co など、検証と収集に必要なホストをネットワーク許可に加えるか。今回の次点 Rattle も github 403 で見送り。
- （継続）run_state.py / meeting_brief.py の日付を TZ=Asia/Tokyo にそろえるか（meeting.md も変える必要があり、会議では変えられない）。
- 今回の提案に needs_user の案は無し。
