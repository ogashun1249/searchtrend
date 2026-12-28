---
type: idea
product: ウラヅケ
title: ウラヅケ｜AIが書いた権限処理を証明つきで納める PDD Kit 形式検証の事業化
keyword: PDD Kit 形式検証 事業
slug: proof-driven-agent-code-assurance
date: 2026-12-29
scale: small
level: 中級
description: AIが書いたコードを証明で確かめる PDD Kit から、日本の開発会社のログイン・権限・料金計算を1機能ずつ検証する受託サービス「ウラヅケ」を設計しました。買う顧客がいる証拠はまだ無く、有償の試行で確かめることが条件です。
tags: [形式検証, PDD Kit, AIコーディング, 受託開発, セキュリティ]
org: Microsoft Research / GitHub Next
stack: [PDD Kit, LemmaScript, Verus, Gobra, Claude Code, GitHub Actions]
sources:
  - https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/
  - https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md
  - https://raw.githubusercontent.com/githubnext/pdd-kit/main/packages/core/docs/proof-backends.md
  - https://raw.githubusercontent.com/githubnext/pdd-kit/main/research/verification-scope.md
  - https://raw.githubusercontent.com/midspiral/LemmaScript/HEAD/README.md
  - https://raw.githubusercontent.com/midspiral/node-casbin-lemmascript/lemmascript/README_LemmaScript.md
  - https://raw.githubusercontent.com/midspiral/hono-lemmascript/lemmascript/README_LemmaScript.md
  - https://arxiv.org/html/2509.22908
  - https://atmarkit.itmedia.co.jp/ait/articles/2606/16/news041.html
  - https://atmarkit.itmedia.co.jp/ait/articles/2603/25/news052.html
  - https://www.ipa.go.jp/jinzai/ics/core_human_resource/final_project/2025/tbl5kb000000ag23-att/tbl5kb000000ag9u.pdf
  - https://it.impress.co.jp/articles/-/29417
  - https://response.jp/release/dreamnews/20260824/305909.html
  - https://www.certora.com/pricing
  - https://www.certora.com/services/formal-verification
  - https://it-trend.jp/security_assessment_service/article/61-7052
  - https://glonce.com/truth-harmonic-and-rivals-bet-ai-can-make/
  - https://kiro.dev/docs/specs/correctness/
  - https://siliconangle.com/2026/03/12/verifiable-ai-startup-axiom-raises-200m-prove-ai-generated-code-safe/
  - https://unite.ai/and-truth-raises-70m-seed-to-build-universal-verification-machine-for-code
  - https://www.formaltech.co.jp/
analysis: runs/2026-12-29/ideas/analysis/pdd-kit-proof-driven-development.md
---

> **この記事のポイント**
> - Microsoft Research が 2026年11月5日に紹介した PDD Kit は、AIが書いたコードが人の承認した規則を守るかを、数学の証明で確かめる道具です。
> - 日本の開発会社に、ログイン・権限・料金計算の1機能ずつを証明して納め、その後の維持も引き受ける受託サービス「ウラヅケ」を売る案です。
> - 道具は無料で公開済みなので数人で始められます。ただし有料で買う顧客がいる証拠は無く、有償の試行で確かめることが条件です。

## 研究：AIが書いたコードを証明で確かめる PDD Kit

PDD Kit は、Microsoft Research と GitHub Next の道具です。{{コーディングエージェント|人の指示を受けて、コードを書く・直す・テストする作業を進めるAIのこと}}に組み込んで使い、2026年11月5日の公式ブログで使用例が紹介されました。

中心にあるのは{{形式検証|プログラムが決めた規則を守ることを、数学の証明で確かめる方法のこと}}です。{{README|道具の作者が、使い方や制限をまとめた説明書のこと}} は「50ドル以上は送料無料」の例で説明しています。49.99ドルと50.01ドルのテストは通るのに、ちょうど50ドルで送料を取ってしまう誤りです。テストは選んだ例しか見ませんが、証明は対象の入力をすべて扱います。証明の道具は前からあり、新しいのは言葉の確認から報告までを1つの手順にしたことです。

### 実証はどこまで進んでいるか

| 事例 | 分かったこと | 分からないこと |
|---|---|---|
| PDD Kit のブログ | 約5,000行の Rust 製の見本アプリ（ペットショップ）で、ログイン処理を証明 | 開発元の見本アプリの1機能だけ。レビューやテストだけの場合との比較は無い |
| LemmaScript の node-casbin | 公開されている権限判定の部品を証明し、既存テスト217件も通過 | 別の道具の開発元による事例で、顧客の案件ではない |
| Vericoding（2025年9月） | AIが証明つきコードを書けた割合は、使う言語により27〜82% | 規則は最初から与えられ、人の意図から規則を作る作業は測っていない |

**調べた範囲では、アプリの機能を PDD Kit で証明した公表事例は見本アプリのログイン処理1件だけで、比較実験は見つかりませんでした**。「レビュー時間が何割減る」と客に言える数字は、まだありません。

この実証は、データベースの参照、パスワードの照合、時計の読み取りなど6つの部品を、証明せずに前提としています。開発元は、証明にはまだ手間がかかるとも書いています。受託の採算に響きます。

11月のブログの時点では、対応する言語は Rust だけと書かれています。TypeScript は現在の README の対応表にありますが、PDD Kit で TypeScript の業務コードを証明した公表事例は見つかりませんでした。最初の商品は TypeScript が対象なので、自分たちの見本で確かめます。

### なぜ事業になるのか

@IT が 2026年6月に報じた国内調査では、レビュー経験者277人の約9割が負担増を感じ、322人のうち約8割がAI生成コード起因のバグや障害の修正を経験していました。

IPA の人材育成プログラムのガイド（2025年）は、複雑な認証や権限管理の問題は「自動検出が難しく」、手作業の診断が欠かせないとします。人が承認した規則を証明する手順は、ここに合います。ただし、上の調査は、形式検証を買いたいかは聞いていません。

## 技術のしくみ：言葉の規則がコードの証明になるまで

![人の説明が規則になり、承認、証明、CI の検査を経て、4区分の報告書になる流れ](fig:how-it-works)

1. 入力は、対象のコードと「自分が出した請求書は承認できない」のような普段の言葉の説明です。
2. エージェントがコードとテストを読み、決まっていない点を人に質問します。
3. 答えを{{形式仕様|プログラムが守る規則を、あいまいさの無い論理の式で書いたもののこと}}に直します。TypeScript なら、関数の上に `//@` で始まる注釈として書きます。
4. わざとバグを入れても証明が通るなら、規則がゆるすぎます。こうして規則の側も点検し、人が承認します。
5. {{検証器|コードと規則を読み、規則が破られる場合が無いかを論理で調べるプログラムのこと}}が証明します。TypeScript は {{LemmaScript|注釈つきの TypeScript を、証明用の言語に翻訳して確かめる道具のこと}} が {{Lean|数学の証明を書き、正しいかをコンピューターで検査できる言語のこと}} に翻訳し、Rust は {{Verus|Rust のコードに規則を書き足し、守られているかを証明する道具のこと}}、Go は Gobra がコードをそのまま調べます。
6. 出力は証明の付いたコードと報告書です。検査を {{CI|コードを変えるたびに、検査やテストを自動で実行するしくみのこと}} に足すと、後の変更で規則が破れた時に止まります。

報告書は、証明済み、テスト済み、前提として信頼、対象外の4区分です。証明していない所も見えます。

### ここが新しい

全入力の証明は、従来の形式検証でもできます。PDD Kit の新しさは、言葉の確認、規則の点検、証明、報告を1つの手順にした点にあります。下の図と表は、テストと比べたものです。

![例だけを確かめるテストと、承認した規則を全入力で確かめる PDD Kit の違い](fig:before-after)

| 比べる点 | テストと目視レビュー | PDD Kit |
|---|---|---|
| 確かめる範囲 | 選んだ例だけ | 規則が対象とする全入力 |
| 人が読むもの | 変更されたコード | 普段の言葉で説明された規則と前提 |
| 後の変更 | 例から漏れた誤りは通る | 規則が破れると CI の証明が失敗 |
| 残る弱点 | 例の漏れ | 規則そのものの誤りや漏れ |

README も、証明が保証するのは承認した規則だけだと断っています。

証明できないコードもあります。PDD Kit 自身の TypeScript でも、入口のファイルは検証器に拒まれ、判断の規則だけを別ファイルに切り出しています。

### 技術スタック

| 層 | 使うもの |
|---|---|
| 手順と道具 | PDD Kit（{{MIT ライセンス|著作権表示などを残せば、商用でも自由に使える公開ソフトの利用条件のこと}}、版を固定） |
| 証明 | LemmaScript（TypeScript）、Verus（Rust）、Gobra（Go）、Pulse（C#） |
| エージェント | Claude Code、Codex、Copilot CLI など |
| 自動検査 | {{GitHub Actions|GitHub の上で、検査やテストを自動で動かすCIのサービスのこと}} |
| データ | 規則、前提、承認者の記録。顧客ごとに実行環境を分ける |

Python は証明できず、テストで確かめる「前提として信頼」の扱いです。Java は対応表にありません。

## 市場：隣の市場は大きいが、狙う範囲の数字は無い

| 調査 | 範囲 | 数字 |
|---|---|---|
| 矢野経済研究所 | 国内サイバーセキュリティ（製品とサービス） | 2025年度 1兆9471億円、2026年度予測 2兆1220億円 |
| IMARC | 日本の自動テスト | 2025年 17億ドル、2034年予測 51億ドル（年平均 12.92%） |

範囲が違うため足せません。ウェブアプリの形式検証だけの市場規模は見つかりませんでした。

最初の客は、(1) TypeScript・Rust・Go・C# で開発し、(2) AIにコードを書かせ、(3) 権限や料金計算の誤りが取引先への説明問題になる受託開発会社と {{SaaS|インターネット越しに、月額などで使うソフトウェアのこと}} 企業です。

Java は、ある求人サイトのフリーランス案件で18.67%を占めて1位（2026年2月、@IT）ですが、この層は当面取れません。

### 競合と実装例

| 企業・サービス | していること | この研究を使うと何が違うか |
|---|---|---|
| PDD Kit（本家） | 無料の道具。研究プロトタイプで、質問への応答時間の約束は無い | 日本語の聞き取り、対象の切り出し、証明の維持を引き受ける |
| Kiro（AWS） | 規則から多数の入力を作ってテスト。形式検証ではないと公式文書に明記 | 対象の関数は全入力を証明する |
| Certora | 有償の形式検証。掲載例は{{スマートコントラクト|ブロックチェーン上で、決めた条件どおりに自動で動く契約プログラムのこと}}が中心 | 日本の業務ウェブアプリに絞る |
| Axiom、&Truth | 検証するAIの基盤を開発。それぞれ2億ドル、7000万ドルを調達 | 基盤では競わず、導入を支援する。将来は強い競合 |
| フォーマルテック（日本） | {{モデル検査|設計を模型にして、起こり得る状態を機械で調べ尽くす方法のこと}}の請負と人材育成 | 出荷するコードそのものの証明を CI で維持する |

日本の業務ウェブアプリ向けの証明支援は検索で見つかりませんでしたが、いないとは言い切れません。

## ビジネスモデル：1機能の検証から維持契約へ

参考にするのは2つです。Certora は、専門家の検証が個別見積もり、製品の企業向けプランが月3,000ドルからです（公式の料金表）。日本のウェブアプリの手動診断は、10〜20画面で20万〜100万円程度が目安とされます（ITトレンド）。払うのは開発会社か SaaS 企業です。下は仮の値段で、客に確かめていません。

| プラン | 中身 | 仮の値段 |
|---|---|---|
| 有償の試行 | 1機能の聞き取り、規則、証明、報告書 | 1件 40万円 |
| 1機能の検証 | 試行の内容に、対象の切り出しと CI への組み込みを追加 | 1件 80万円 |
| 維持契約 | 証明が失敗した時の原因の切り分け、検証器の版の更新 | 月 10万円 |

1件に何人日かかるかは、まだ測っていません。40万円や80万円で赤字にならないかは、有償の試行で工数を記録して確かめます。初回は人の作業が中心で粗利は低く、権限・料金・状態の移り変わりの規則をひな形にし、次の案件で使い回せるかで利益が決まります。

いちばんの不安は支払い意思です。Wired の報道を要約した記事によると、企業は形式検証にめったにお金を払いません。費用がリスクに見合わない、開発が遅れる、という理由です（元記事は未確認）。

そこで、(1) 権限判定の見本を公開し、(2) 有償の試行で、工数、見つかった問題、客が規則を読めたかを記録し、(3) 維持契約に進み、(4) 繰り返す作業だけを製品にします。

## プロダクト：ウラヅケの中身

### 使う人と場面

想定は、社員15人の受託開発会社の技術責任者です。請求書の承認システムを TypeScript で作り、コードの多くはAIが書いています。納品先からは「他人の請求書を承認できてしまわないか」と聞かれています。

| 時期 | 技術責任者がすること | ウラヅケで起きること |
|---|---|---|
| 1日目 | 承認の可否を決める関数を1つ指定 | 証明できる形か、切り出しが要るかを判定 |
| 3日目 | 「代理の承認者は、自分の申請を承認できるか」などの質問に答える | 答えを規則にし、わざとバグを入れて点検 |
| 5日目 | 規則の一覧を読み、納品先の担当者と一緒に承認 | 検証器が証明。失敗したらコードか規則を直す |
| 10日目 | 証明の付いた{{プルリクエスト|コードの変更を取り込む前に、確認を頼むための申請のこと}}を取り込む | CI に検査が入り、4区分の報告書が届く |
| 翌月以降 | いつも通りAIに機能を足させる | 規則が破れると取り込み前に止まり、原因の連絡が来る |

日数は想定で、実績ではありません。

### 主な機能

| 機能 | 何ができるか | 使う技術 |
|---|---|---|
| 対象の診断 | 関数を選ぶと、証明できるか、テスト止まりかが出る | PDD Kit の検証器の判定コマンド |
| 規則の確認シート | 日本語の質問に「はい・いいえ」で答え、規則を承認する | エージェント、承認者の記録 |
| 規則の点検 | わざと壊したコードで証明が失敗するかを見る | PDD Kit の点検コマンド |
| 証明つき変更 | 規則と証明が入った変更案が GitHub に届く | LemmaScript、Verus、Gobra |
| 失敗の切り分け | 証明の失敗が、仕様の変更かバグかを日本語で返す | GitHub Actions、担当者の確認 |
| 保証範囲の報告書 | 4区分と前提を、納品先に渡せる文書にする | 報告書のひな形 |

![請求書承認の規則ごとに、証明済み・テスト済み・前提・対象外が並ぶ報告書画面の表示例](fig:screen)

### システム構成

![顧客の GitHub から切り出した関数と必要な型・テストを専用の環境に渡して証明し、変更案と報告書を返す構成](fig:architecture)

顧客の{{リポジトリ|コードと変更の履歴をまとめて保管する場所のこと}}から、対象の関数と、それに必要な型・テストだけを顧客別の実行環境に取り込みます。この範囲のコードは外部のAIにも送るため、事前の同意が要ります。証明の検査は顧客側の CI で動きます。

### 提供の形

GitHub 上の受託作業で、納品物は変更案、CI の設定、日本語の報告書です。

### 応用と取り入れ方

| 応用先 | 中身 | 根拠 |
|---|---|---|
| ウェブの防御部品 | 接続元の制限や {{Cookie|ログイン状態などを覚えるため、ブラウザーに保存される小さなデータのこと}} の処理が、すり抜けられないことを証明 | LemmaScript の hono の事例。公表済みの欠陥が対象で、未知のバグを見つける力は測っていない |
| 料金計算 | 割引と送料の境目の誤りを防ぐ | PDD Kit の README の例 |

既存の開発には CI の必須チェックとして足せます。脆弱性診断の会社なら、手動診断に権限の証明を足せます。

手元で試すなら、README の手順で入れて、エージェントに「Verify my codebase.」と頼みます。今回は公開資料を読んだだけで、筆者は動かしていません。

世界的には、AIのコードの確認を、全行を読む作業から規則を決める作業へ移す試みの1つです。

### MVP と開発の順番

最初の 3〜6 か月は、開発者2人と営業兼任1人を目安にします。主な費用は検証に詳しい人の確保です。期間と人数は筆者の想定で、出典のある見積もりではありません。見本づくりの工数を測って見直します。

| 入れる | 入れない |
|---|---|
| TypeScript の権限判定だけ | Java と Python、アプリ全体の証明 |
| 確認シート、報告書のひな形、CI への組み込み | 報告書と承認の画面（最初は文書で渡す） |

最初の2か月で権限判定の見本と報告書を公開します。最初の客は、AI開発を発信する受託開発会社と脆弱性診断会社に見本を見せて探します。

次に Rust と Go への対応を足します（Go は外部に依存しないパッケージだけ）。

## 検証：条件付きの go

| 項目 | 判定 | 理由 |
|---|---|---|
| 顧客の課題の強さ | ○ | 約9割がレビューの負担増を感じる。形式検証への需要は聞いていない |
| 市場規模と成長 | △ | 隣の市場は成長予測。形式検証だけの数字は無い |
| 競合と差別化 | △ | 海外大手の対象は別。無料の道具が良くなるほど差は縮む |
| 技術の成熟度 | △ | 研究プロトタイプ。LemmaScript も試用版（Tech Preview）の段階 |
| 必要な資金と期間 | ○ | 専用設備やモデルの学習が要らず、数人で始められる |
| 規制・法務 | △ | コードを外部のAIに送る同意と、「証明済み」の範囲と責任の契約が要る。専門家の確認は未実施 |
| 知財とライセンス | ○ | PDD Kit は MIT。検証器ごとの条件は確認が要り、特許は調べていない |
| 販売チャネル | △ | 受託開発会社や診断会社との提携が候補。購入の証拠は無い |
| 収益性（単価・継続性） | △ | 参考の価格はあるが、支払い意思は未確認 |
| 主なリスクと打ち手 | △ | 下の3点 |

- 規則が間違ったまま証明される。技術責任者と納品先の2人で承認し、報告書に前提を必ず書く
- 本家が日本語の支援まで提供する。規則のひな形と業務の聞き取りに価値を置き、差が消えたらやめる
- Java と Python に使えない。対応言語の1機能に絞り、証明していない部分は報告書に明記する

やめる条件は、有償の試行を買う会社が現れない時と、規則の合意に手動診断より手間がかかる時です。

## まとめ

- TypeScript で権限判定を書いた経験のある人なら、1つの関数を PDD Kit で証明し、かかった時間を記録するところから始められます。
- 次に、その報告書を開発会社に見せ、「有償なら頼むか」を聞きます。無料なら試すという返事は需要に数えません。

## 参考リンク

- [Microsoft Research Blog: PDD Kit](https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/)
- [PDD Kit README](https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md)
- [PDD Kit 対応言語と検証器](https://raw.githubusercontent.com/githubnext/pdd-kit/main/packages/core/docs/proof-backends.md)
- [PDD Kit 自身の検証範囲](https://raw.githubusercontent.com/githubnext/pdd-kit/main/research/verification-scope.md)
- [LemmaScript](https://raw.githubusercontent.com/midspiral/LemmaScript/HEAD/README.md)
- [node-casbin の検証](https://raw.githubusercontent.com/midspiral/node-casbin-lemmascript/lemmascript/README_LemmaScript.md)
- [hono の検証](https://raw.githubusercontent.com/midspiral/hono-lemmascript/lemmascript/README_LemmaScript.md)
- [Vericoding ベンチマーク](https://arxiv.org/html/2509.22908)
- [@IT: AI生成コードのレビュー調査](https://atmarkit.itmedia.co.jp/ait/articles/2606/16/news041.html)
- [@IT: 言語別の案件比率](https://atmarkit.itmedia.co.jp/ait/articles/2603/25/news052.html)
- [IPA 人材育成プログラムのガイド](https://www.ipa.go.jp/jinzai/ics/core_human_resource/final_project/2025/tbl5kb000000ag23-att/tbl5kb000000ag9u.pdf)
- [IT Leaders: 国内セキュリティ市場](https://it.impress.co.jp/articles/-/29417)
- [IMARC: 日本の自動テスト市場](https://response.jp/release/dreamnews/20260824/305909.html)
- [Certora 料金](https://www.certora.com/pricing)
- [Certora 形式検証](https://www.certora.com/services/formal-verification)
- [ITトレンド: 診断費用](https://it-trend.jp/security_assessment_service/article/61-7052)
- [Wired の報道の要約](https://glonce.com/truth-harmonic-and-rivals-bet-ai-can-make/)
- [Kiro: correctness](https://kiro.dev/docs/specs/correctness/)
- [SiliconANGLE: Axiom](https://siliconangle.com/2026/03/12/verifiable-ai-startup-axiom-raises-200m-prove-ai-generated-code-safe/)
- [Unite.AI: &Truth](https://unite.ai/and-truth-raises-70m-seed-to-build-universal-verification-machine-for-code)
- [フォーマルテック](https://www.formaltech.co.jp/)
