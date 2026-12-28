# pdd-kit-proof-driven-development

判定: **go（条件付き）** / 規模: **small**

ログイン・権限・決済のような狭い範囲に絞り、日本の開発会社に仕様づくりから証明の維持までを届ける小さな受託は、参入の余地があると判断した。IPA のガイドは権限管理やビジネスロジックの問題は自動検出が難しいとし、海外の大手は別の対象（スマートコントラクト、C、RISC-V のメモリ安全性）が中心で、PDD Kit 自体は応答時間の約束がない研究プロトタイプである。ただし有料で買う顧客がいる証拠は無く、Java と Python には使えないため、有償の試行で支払い意思を確かめることを go の条件とする。

## 1. 研究の中身

- PDD Kit は、Microsoft Research と GitHub Next の道具である。コーディングエージェントが、人の説明から論理の規則（仕様）を書き、人が承認し、検証器がコードを証明し、CI に検査を足す（https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md）。
- 新しいのは検証器ではない。平易な言葉での意図の確認、仕様の点検、証明、CI、報告を1つの手順にまとめた点である。結果は Proven / Tested / Trusted / Not applicable の4区分で示す（https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md）。
- 対応言語は README では Lean、Rust、TypeScript、C、C#、Go。11月のブログは Rust のみとしており、その後に広がったと読める（https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md 、https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/）。Python などは証明できず、テストだけの扱いになる（https://raw.githubusercontent.com/githubnext/pdd-kit/main/packages/core/docs/proof-backends.md）。Java は対応表に無い（https://raw.githubusercontent.com/githubnext/pdd-kit/main/packages/core/docs/proof-backends.md）。
- 限界: 「A proof covers only the rules you approve.」規則が誤っていれば、証明されたコードも誤る（https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md）。
- 利用条件: MIT ライセンス（https://raw.githubusercontent.com/githubnext/pdd-kit/main/LICENSE.md）。含まれる第三者の技能には Apache-2.0 などのものがある（https://raw.githubusercontent.com/githubnext/pdd-kit/main/THIRD_PARTY_NOTICES.md）。研究プロトタイプで、応答時間の約束は無い（https://raw.githubusercontent.com/githubnext/pdd-kit/main/SUPPORT.md）。特許は調べていない。

### 評価実験の中身

**1. PDD Kit の Pet Store ログイン検証（事例1件）**（用途との一致: partial）
- 問題: Rust 製の店舗アプリ（約5,000行）のログイン処理と、平易な言葉の要件2つを渡し、処理が形式仕様を全入力で満たすかを Verus で判定する。
- 比べた条件: 比べる相手の無い事例の紹介。従来のレビューやテストだけの場合との比較、時間や費用の比較は無い。仕様の確認として、保証条項ごとに1つずつわざとバグを入れて証明が失敗するかを見ている。
- 原文: 「You only get a token with the right password.」（https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/）
- 用途との違い: 開発元が自ら用意した見本アプリの1機能で、第三者の顧客の業務コードではなく、効果の比較値も無い。

**2. LemmaScript による node-casbin と hono の検証（事例2件）**（用途との一致: partial）
- 問題: 既存の TypeScript 製オープンソースの権限判定・IP 制限・Cookie 処理などのコードに仕様の注釈を付け、性質が全入力で成り立つかを Lean または Dafny で判定する。
- 比べた条件: 比べる相手の無い事例の紹介。検証用に一部の関数を切り出した後、既存テスト（casbin は217件、hono の IP 制限は6件）が通ることを確認している。hono の対象は公表済みの CVE で、未知の欠陥の発見率を測ったものではない。
- 原文: 「All 217 existing tests pass with verified code wired in.」（https://raw.githubusercontent.com/midspiral/node-casbin-lemmascript/lemmascript/README_LemmaScript.md）
- 用途との違い: 権限まわりの既存コードという対象は用途と同じだが、LemmaScript の開発元による公開ライブラリの事例で、PDD Kit を使った顧客案件ではない。

**3. Vericoding ベンチマーク**（用途との一致: partial）
- 問題: 形式仕様を入力し、仕様を満たすことが証明されたコードを LLM に書かせる。
- 比べた条件: 言語（Dafny / Verus・Rust / Lean）ごとの成功率と、形式仕様に自然言語の説明を足した場合・足さない場合。
- 原文: 「We find vericoding success rates of 27% in Lean, 44% in Verus/Rust and 82% in Dafny using off-the-shelf LLMs.」（https://arxiv.org/html/2509.22908）
- 用途との違い: 仕様は最初から与えられており、事業の中心である「意図から仕様を作る」作業と既存コードの検証は測っていない。2025年9月時点の結果で、開いたのは要旨と序論まで。

3件とも partial で、same は無い。「証明を使うとレビュー時間や障害が何割減る」と言える比較実験は見つからなかった。hono の事例は公表済みの CVE を対象にしており（https://raw.githubusercontent.com/midspiral/hono-lemmascript/lemmascript/README_LemmaScript.md）、未知のバグを見つける力の根拠にはしない。

PDD Kit の開発自体も参考になる。TypeScript の入口のファイルは検証器に拒まれたため、判断の規則だけを別ファイルに切り出して証明している（https://raw.githubusercontent.com/githubnext/pdd-kit/main/research/verification-scope.md）。「アプリ全体を証明する」とは売れない。

## 2. 市場

- 日本の情報サービス業全体。受託開発以外も含む上位の市場で、狙う市場ではない: 43.5兆円（2024年の売上高）（https://www.stat.go.jp/data/kkj/kekka/pdf/2025gaiyo1.pdf）
- 国内サイバーセキュリティ市場（製品とサービス、矢野経済研究所）: 1兆9471億円（2025年度、前年度比9.2%増）、2026年度予測2兆1220億円（https://it.impress.co.jp/articles/-/29417）
- 日本の自動テスト市場（IMARC の発表）: 17億米ドル（2025年）、2034年に51億米ドル、CAGR 12.92%の予測（https://response.jp/release/dreamnews/20260824/305909.html）
- 世界のソフトウェアテスト市場（Mordor Intelligence）。日本のテスト市場とは範囲が違う: 544.4億米ドル（2026年）、2031年に999.4億米ドル、CAGR 12.92%の予測（https://www.mordorintelligence.com/ja/industry-reports/software-testing-market）

どれも隣接する市場で、範囲が違うので足し合わせられない。ウェブアプリの形式検証だけの市場規模は見つからなかった。

狙える市場（SAM）は、日本の受託開発会社と SaaS 企業のうち、(1) TypeScript・Rust・Go・C# で開発し、(2) AIにコードを書かせ、(3) 権限・ログイン・料金計算の誤りが取引先への説明問題になる会社。金額は出典が無いため出さない。Java は、ある求人サイトのフリーランス案件で18.67%を占め件数1位（2026年2月、https://atmarkit.itmedia.co.jp/ait/articles/2603/25/news052.html）で、この層は当面取れない。

## 3. 競合と実装例

- **PDD Kit（本家、MIT ライセンス）**: 道具は無料だが研究プロトタイプで、応答時間の約束は無い。日本語での仕様の聞き取り、対象の切り出し、版の固定、証明の維持を引き受ける点が違い（https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md）
- **Kiro（AWS）**: 仕様から性質ベースのテストを作るが、公式文書が形式検証ではないと明記。こちらは対象の関数について全入力の証明を付ける（https://kiro.dev/docs/specs/correctness/）
- **Certora**: 最も近い有償の先行例。掲載されている例はスマートコントラクトの資産保全や権限が中心。こちらは日本の業務ウェブアプリの TypeScript・Rust・Go・C# に絞る（https://www.certora.com/services/formal-verification）
- **Theorem（Anthropic と共同研究）**: 公表された共同研究は、入力でクラッシュしないことを RISC-V のバイナリで証明するもの。こちらは「誰が何をしてよいか」という業務の規則を扱う（https://www.unite.ai/anthropic-says-claude-proved-security-properties-across-123-libraries/）
- **Axiom**: 2億ドルを調達し、Lean で検証済みの出力を作るAIを開発。基盤側の競合になり得るが、日本の中小の開発会社への導入支援とは提供の形が違う（https://siliconangle.com/2026/03/12/verifiable-ai-startup-axiom-raises-200m-prove-ai-generated-code-safe/）
- **&Truth**: シード7000万ドル。任意の言語のコードを証明する仕組みを構築中と報じられた段階。将来の強い競合（https://unite.ai/and-truth-raises-70m-seed-to-build-universal-verification-machine-for-code）
- **Harmonic（Aristotle）**: 報道によると C と Verilog の検証に対応し、半導体企業などと評価中。ウェブアプリの業務規則とは対象が違う（https://glonce.com/truth-harmonic-and-rivals-bet-ai-can-make/）
- **フォーマルテック（日本）**: モデル検査の専門企業で、請負と育成を提供。設計のモデルではなく、出荷するコードそのものの証明を CI で維持する点が違い（https://www.formaltech.co.jp/）

### 誰が、なぜ既存のものでは足りないのか

- **誰が**: AIで開発する日本の中小の開発会社・SaaS 企業の技術責任者。レビュー経験者277人の約9割が負担増を感じ、322人への調査では約8割がAI生成コード起因のバグや障害の修正を経験した（2026年2月調査、https://atmarkit.itmedia.co.jp/ait/articles/2606/16/news041.html）。別の世界調査（1026人）では76%が、AIのコード生成に検証が追い付いていないと答えた（https://atmarkit.itmedia.co.jp/ait/articles/2612/24/news035.html）。後者は検証製品を売る Sonar の調査で、日本だけの数字ではない。
- **診断ツールでは足りない理由**: IPA の人材育成プログラムのガイドは、ビジネスロジックに深く依存する脆弱性や複雑な認証・権限管理の問題は「自動検出が難しく」、手動診断が不可欠とする（2025年、https://www.ipa.go.jp/jinzai/ics/core_human_resource/final_project/2025/tbl5kb000000ag23-att/tbl5kb000000ag9u.pdf）。認可のテストパターンを人手で作るには時間とコストがかかるとの指摘もある（https://atmarkit.itmedia.co.jp/ait/articles/2612/08/news008.html）。
- **本家の道具だけでは足りない理由**: 規則を承認するのは利用者で、検証できる形への切り出しも要る。応答時間の約束も無い（https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md 、https://raw.githubusercontent.com/githubnext/pdd-kit/main/research/verification-scope.md 、https://raw.githubusercontent.com/githubnext/pdd-kit/main/SUPPORT.md）。
- **国内の状況**: NTT データの技術者は、形式手法は IT システム開発ではあまり活用が進んでいなかったと書いている（2025年7月、https://zenn.dev/nttdata_tech/articles/29c286e7c05c33）。日本の業務ウェブアプリ向けの証明支援は今回の検索では見つからなかったが、無いことの証明ではない。

### 反対の材料

Wired の報道の要約によると、企業は形式検証にめったにお金を払わない。複数の中規模の技術企業は、費用がリスクに見合わないことや、検証待ちで開発が遅れることを理由に挙げた。検証済みのソフトウェアから別の方法でバグが見つかった例もある（https://glonce.com/truth-harmonic-and-rivals-bet-ai-can-make/。元記事は開いていない）。

## 4. ビジネスモデル

- 個別見積もりの検証案件＋製品の月額・従量: Certora（AutoProver Pro は月120ドルの利用権＋従量、Enterprise は月3,000ドルから、専門家の検証は個別見積もり）（https://www.certora.com/pricing）
- 対象の数で見積もる専門家の診断: 日本のウェブアプリ手動診断（1画面2万〜5万円、10〜20画面で20万〜100万円程度が目安とされる）（https://it-trend.jp/security_assessment_service/article/61-7052）

- **誰が払うか**: 開発会社か SaaS 企業。初回は1機能の固定範囲の検証、その後は CI と証明を維持する月額。価格は未検証で、上の2つを上下の目安に見積もる。
- **粗利の出方**: 初回は人の作業が中心で粗利は低い。権限・料金・状態遷移の仕様のひな形を使い回せるほど改善する。AIの利用料と証明のやり直しが変動費になる。
- **立ち上げの順番**: (1) 公開リポジトリで権限判定の見本を作る。(2) 有償の試行で、工数、見つかった問題、顧客が仕様を読めたかを記録する。(3) 維持契約に進む。(4) 繰り返しが見えたらひな形と報告書を製品にする。
- **やめる条件**: 有償の試行を買う会社が現れない、仕様の合意に手動診断より手間がかかる、本家が日本語の支援まで提供する。

## 5. 提供の形

1. GitHub 上の開発に入る検証支援: 開発会社の技術責任者が、ログイン・権限・決済の関数を公開前に指定し、仕様と証明を含むプルリクエストと日本語の報告書を受け取る。
2. CI の維持契約: 変更のたびに証明を実行し、失敗した時に仕様の変更かバグかを切り分ける。検証器の版の更新も引き受ける。
3. 発注元に見せる保証範囲の報告書: 証明済み・テスト済み・前提として信頼・対象外の4区分を、受託開発の納品時に説明する資料にする。

## 6. 技術スタック

- PDD Kit（MIT、版を固定）
- LemmaScript（TypeScript）、Verus（Rust）、Gobra（Go）、Pulse（C / C#）、Lean 4、Dafny、Z3
- TLA+（複数の処理が関わる手順のモデル）
- Claude Code・Codex・Copilot CLI などのコーディングエージェント
- GitHub Actions（証明を CI の必須チェックにする）
- 顧客ごとに分けた実行環境と、仕様・前提・承認者の記録

LemmaScript も Tech Preview の段階である（https://raw.githubusercontent.com/midspiral/LemmaScript/HEAD/README.md）。

## 7. 規模の分類

**small**。検証器とエージェント用の道具は公開済みで、専用設備やモデルの学習が要らず、数人で1機能の検証から始められる。全言語に対応する検証基盤を自作するなら large になり、Axiom（2億ドル調達、https://siliconangle.com/2026/03/12/verifiable-ai-startup-axiom-raises-200m-prove-ai-generated-code-safe/）や &Truth（7000万ドル、https://unite.ai/and-truth-raises-70m-seed-to-build-universal-verification-machine-for-code）と正面から競うことになるので避ける。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
| --- | --- | --- | --- |
| 顧客の課題の強さ | ○ | レビュー経験者277人の約9割が負担増を感じ、322人への調査では約8割がAI生成コード起因のバグ修正を経験。IPA のガイドも権限管理やビジネスロジックは自動検出が難しいとする。ただし形式検証そのものへの需要を聞いた調査ではない | https://atmarkit.itmedia.co.jp/ait/articles/2606/16/news041.html |
| 市場規模と成長 | △ | 隣接するセキュリティと自動テストの市場は成長予測だが、ウェブアプリの形式検証だけの市場規模は見つからなかった | https://it.impress.co.jp/articles/-/29417 |
| 競合と差別化 | △ | 海外の有力企業は資金が厚いが、公表された中心の対象は別。日本の業務ウェブアプリ向けの証明支援は今回の検索では見つからなかった（無いとは言い切れない）。無料の道具が良くなるほど差は縮む | https://www.certora.com/services/formal-verification |
| 技術の成熟度 | △ | TRL 4〜5 相当（本調査の見立て）。PDD Kit は研究プロトタイプ、LemmaScript は Tech Preview。PDD Kit 自身の TypeScript でも入口のファイルは検証器に拒まれ、規則を別ファイルへ切り出している | https://raw.githubusercontent.com/githubnext/pdd-kit/main/research/verification-scope.md |
| 必要な資金と期間 | ○ | 道具は公開済みで専用設備やモデルの学習は不要。数人で1機能の試行から始められる。検証に詳しい人材の確保が主な費用になる（金額の出典は無い） | https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md |
| 規制・法務 | △ | 特別な許認可は確認していない。顧客のソースコードを外部のAIに送る同意、秘密保持、「証明済み」の範囲と責任の契約が要る。専門家の確認は未実施 | なし（本調査の判断） |
| 知財とライセンス | ○ | PDD Kit は MIT。取り込まれた第三者の技能は Apache-2.0 などで、検証器ごとの条件の確認が要る。特許は調べていない | https://raw.githubusercontent.com/githubnext/pdd-kit/main/LICENSE.md |
| 販売チャネル | △ | 受託開発会社や脆弱性診断会社との提携が候補。日本の受託開発会社が PDD Kit を紹介する記事を出しており関心の兆しはあるが、購入の証拠ではない | https://just-fit.jp/blog/ai-news-20261023-pdd-kit-proof.html |
| 収益性（単価・継続性） | △ | Certora の月額と個別見積もり、手動診断の価格は参考になる。一方、企業は形式検証にめったにお金を払わないとの報道があり、支払い意思は未確認 | https://glonce.com/truth-harmonic-and-rivals-bet-ai-can-make/ |
| 主なリスクと打ち手 | △ | 仕様の誤り、本家への取り込み、Java・Python 非対応が大きい。二者での仕様確認、版の固定、対応言語と1機能への限定で抑える | https://raw.githubusercontent.com/githubnext/pdd-kit/main/packages/core/docs/proof-backends.md |

× は無いが△が7つある。いちばん弱いのは支払い意思で、ここが確かめられるまでは「需要がある」と書かない。

## 確かめられなかったこと

- ブログ本文は curl で開けず、WebFetch の抽出結果で確認した。見つかったバグの具体的な内容は書かれていないとの結果だった。
- PDD Kit を使った顧客案件、第三者の評価、レビュー時間や費用の比較。
- 日本企業が形式検証に払う金額と、国内の競合が本当にいないか。
- 特許と、検証器ごとのライセンスの詳細。

## 出典

- https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/
- https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md
- https://raw.githubusercontent.com/githubnext/pdd-kit/main/packages/core/docs/proof-backends.md
- https://raw.githubusercontent.com/githubnext/pdd-kit/main/research/verification-scope.md
- https://raw.githubusercontent.com/githubnext/pdd-kit/main/SUPPORT.md
- https://raw.githubusercontent.com/githubnext/pdd-kit/main/LICENSE.md
- https://raw.githubusercontent.com/githubnext/pdd-kit/main/THIRD_PARTY_NOTICES.md
- https://raw.githubusercontent.com/midspiral/hono-lemmascript/lemmascript/README_LemmaScript.md
- https://raw.githubusercontent.com/midspiral/node-casbin-lemmascript/lemmascript/README_LemmaScript.md
- https://raw.githubusercontent.com/midspiral/LemmaScript/HEAD/CASE_STUDIES.md
- https://raw.githubusercontent.com/midspiral/LemmaScript/HEAD/README.md
- https://arxiv.org/html/2509.22908
- https://atmarkit.itmedia.co.jp/ait/articles/2606/16/news041.html
- https://atmarkit.itmedia.co.jp/ait/articles/2612/24/news035.html
- https://www.ipa.go.jp/jinzai/ics/core_human_resource/final_project/2025/tbl5kb000000ag23-att/tbl5kb000000ag9u.pdf
- https://atmarkit.itmedia.co.jp/ait/articles/2612/08/news008.html
- https://www.stat.go.jp/data/kkj/kekka/pdf/2025gaiyo1.pdf
- https://it.impress.co.jp/articles/-/29417
- https://response.jp/release/dreamnews/20260824/305909.html
- https://www.mordorintelligence.com/ja/industry-reports/software-testing-market
- https://it-trend.jp/security_assessment_service/article/61-7052
- https://www.certora.com/pricing
- https://www.certora.com/services/formal-verification
- https://siliconangle.com/2026/03/12/verifiable-ai-startup-axiom-raises-200m-prove-ai-generated-code-safe/
- https://unite.ai/and-truth-raises-70m-seed-to-build-universal-verification-machine-for-code
- https://www.unite.ai/anthropic-says-claude-proved-security-properties-across-123-libraries/
- https://glonce.com/truth-harmonic-and-rivals-bet-ai-can-make/
- https://kiro.dev/docs/specs/correctness/
- https://www.formaltech.co.jp/
- https://zenn.dev/nttdata_tech/articles/29c286e7c05c33
- https://atmarkit.itmedia.co.jp/ait/articles/2603/25/news052.html
- https://just-fit.jp/blog/ai-news-20261023-pdd-kit-proof.html
- https://www.ycombinator.com/launches/NZA-theorem-ai-coding-that-is-trustworthy-by-default
