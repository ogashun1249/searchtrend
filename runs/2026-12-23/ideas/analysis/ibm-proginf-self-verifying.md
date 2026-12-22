# ibm-proginf-self-verifying 事業性の検討

- 研究: Programmatic Inference: Compiling Language-Model Requests into Self-Verifying Programs（IBM Research、2026-12-17）
- 一次情報: ブログ https://research.ibm.com/blog/programmatic-inference-compiling-requests-into-self-verifying-programs / 論文 https://arxiv.org/pdf/2612.08326
- 判定: **no-go**、規模: **small**
- 理由: 顧客の一番の困りごとは要件漏れだが、ProgInf は生成プログラムが落とした要件や読み違えた要件を検出できず、指示追従の平均も8Bで46.3にとどまる。日本語での結果は確認できず、アダプタも未公開でライセンスの記載がない。入札の提案書では提案書くんPlusとNJSSがすでに要件照合を提供しており、様式検査や少額案件向けという余地は仮説の段階で、出典では確かめきれなかった。

検討した用途は、案件ごとに要件が変わる文書、とくに自治体プロポーザルの提案書。要件が毎回違うので検査を手で書いておけず、依頼ごとに検査を作る ProgInf に最も合うと考えた。

## 1. 研究の中身

- 新しい点: 依頼ごとに、モデル呼び出しと要件の検査を含む Python プログラムを、学習した生成役（Granite 4.1 の LoRA アダプタ）が書く。実行役は素の Granite で、検査に落ちた呼び出しだけをやり直す（https://research.ibm.com/blog/programmatic-inference-compiling-requests-into-self-verifying-programs）。
- 指示追従7ベンチマークの平均: 3B は 37.4→42.1、8B は 41.0→46.3。3B＋ProgInf が 8B の直接推論を上回る（同上）。
- 伸びは課題で違う: IFBench 8B は 29.7→39.7。一方 TreB の LLM 判定では 8B が 60.8→58.4 と下がった（同上）。
- 追加の負担: 部分的なやり直しで1件あたり約188（3B）／約175（8B）トークン増。遅延の実測はない（https://arxiv.org/pdf/2612.08326）。
- 限界: 生成プログラムが落とした要件、読み違えた要件は検出できない。やり直しの上限に達すると、検査に落ちたままの答えが返ることもある（https://research.ibm.com/blog/programmatic-inference-compiling-requests-into-self-verifying-programs）。検査に通っても全要件を満たした証明にはならない（https://arxiv.org/pdf/2612.08326）。
- 読んだ範囲に記載がなかったこと: 日本語での結果、検査器の誤り率、大型の最先端モデルとの比較（https://arxiv.org/pdf/2612.08326、末尾約1.7万字は未読）。
- 利用条件: Granite 4.1 8B は Apache 2.0 で日本語対応をうたうが、指示学習は英語中心で他言語の性能は下がりうる（https://huggingface.co/ibm-granite/granite-4.1-8b）。ProgInf のアダプタは「近く公開」とされ、時期とライセンスの記載はない（https://research.ibm.com/blog/programmatic-inference-compiling-requests-into-self-verifying-programs）。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 令和6年度 11兆3,728億円（うち中小企業・小規模事業者向け5兆4,003億円、47.5%） | 国等（各府省・独立行政法人・公庫等）の官公需の契約額。地方公共団体は含まず、ソフトの市場ではない | https://www.chusho.meti.go.jp/keiei/torihiki/jisseki/r6.pdf |
| 約28兆円（2026年現在とする記載） | 国内の公共入札市場の契約額。うるるの発表に基づく報道で、ソフトの市場ではない | https://voix.jp/biz/?p=174592 |

- どちらも発注の契約額で、範囲も違うため直接比べられない。提案書の作成・検査ソフトの市場規模と成長率は確かめられなかった。
- SAM（言葉での絞り込み）: 自治体のプロポーザルに自社で提案書を書いて応募する中小企業のうち、専任の入札担当がいない会社。会社数は出典がなく書かない。
- 形式要件の実例: 福岡市のAIごみ分別検索の公募（2026年）は、本編15ページ以内、A4横、12pt以上、提案書に社名とロゴを入れない、と定める。契約上限は924,000円（https://www.city.fukuoka.lg.jp/kankyo/keikaku/business/documents/01aigomikouboyoukou.pdf）。

## 3. 競合と実装例

| 名前 | この研究を使うと何が違うか | 出典 |
|---|---|---|
| 提案書くんPlus（NovaEdge） | 自治体プロポーザルの募集要項・仕様書と提案書を照合し、該当ページつきで指摘。2026-09-28開始。単発49,800円、月74,800円（3案件）から。様式・文字数・ページ数の検査は発表に明記なし。ProgInf は数えられる要件を Python で検査し、実行記録を残せる | https://prtimes.jp/main/html/rd/p/000000001.000175593.html |
| NJSS 提案書作成アシスト機能 β版（うるる） | 要件整理からたたき台まで作り、別のAIが要件を再検証する二段階チェック。2026-07-16開始、料金は記事に記載なし。様式の検査は明記なし。ProgInf との差は、AI同士の確認でなくコードによる検査を混ぜる点 | https://voix.jp/biz/?p=174592 |
| GovDash（米国） | 政府調達向けAIソフト。シリーズBで3,000万ドルを調達（検索結果の見出しで確認、本文は未確認）。日本の自治体の様式への対応は未確認 | https://www.bci.ca/govdash-raises-30m-series-b/ |
| Mellea（OSS、IBM系） | 検査つきのLLMプログラムを人が書く土台。ProgInf はそのプログラムを依頼ごとに自動で書く | https://github.com/generative-computing/mellea |
| Guardrails AI（OSS） | LLM の出力を検証する枠組み（本文は未確認）。ProgInf は要件文から検査自体を作る点が異なる | https://github.com/shreyar/guardrails |

- 余地の仮説: 上限924,000円の案件に単発49,800円の診断を使うと、上限額の約5.4%にあたる（https://www.city.fukuoka.lg.jp/kankyo/keikaku/business/documents/01aigomikouboyoukou.pdf と https://prtimes.jp/main/html/rd/p/000000001.000175593.html から計算）。少額案件の中小企業には重く、様式だけを安く確実に検査する道具に余地があるかもしれない。
- まだ仮説である理由: 競合2社の資料に様式検査の記載がないだけで、ないとは確認していない。ページ数や文字サイズの検査は ProgInf なしでも作れ、競合も追加しやすい。

## 4. ビジネスモデル

- 案件単位の従量＋月額SaaS: 提案書くんPlus: 単発49,800円、月74,800円（3案件）、追加1件24,800円（https://prtimes.jp/main/html/rd/p/000000001.000175593.html）
- 入札情報サービスへの機能追加: NJSS: 案件詳細ページから提案書作成アシストを起動（https://voix.jp/biz/?p=174592）
- オープンウェイト＋商用サポート: Granite 4.1 8B（Apache 2.0）を閉域で動かし、導入と保守で課金する案。Granite はモデル側の例で、この課金の実例は未確認（https://huggingface.co/ibm-granite/granite-4.1-8b）
- 払う人: 提案書を出す企業の営業・提案部門。粗利は推論費よりも、要件一覧を人が確認する手間で決まると見る（当方の見立て）。
- 立ち上げの順番: 過去の募集要項で要件の抽出漏れを測る → 様式の検査だけを単発で売る → 月額と API に広げる。

## 5. 提供の形

- Webアプリ: 募集要項と提案書を上げると、要件一覧を人が承認した後に、ページ数・文字サイズ・社名の混入などをコードで検査し、記録を出す（中小企業の提案担当者が提出前に使う）
- API: 入札支援・文書作成サービスの裏側で、依頼ごとの検査と部分的なやり直しを担う
- 閉域版: 提案書を外部に出せない企業の社内サーバーで小型モデルを動かす

## 6. 技術スタック

- Granite 4.1 3B/8B（実行役）
- ProgInf の LoRA アダプタ（公開とライセンスの確認待ち）
- Mellea（プログラムの実行と再試行）
- 隔離した Python 実行環境
- PDF・Word の解析（ページ数、文字サイズ、メタデータ）
- 要件一覧の承認画面と検査記録の保存
- 日本語の募集要項と正解要件の評価データ

## 7. 規模の分類

small。公開済みの小型モデルと OSS の組み合わせで試作でき、工場や専用チップは要らない。負担は日本語の評価データ作りにある。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 書類審査で落選した企業の約88.2%が、仕様書の要件漏れなど「お作法」の不備を原因に挙げた。ただし入札支援を売る、うるる自身の調査（入札ロス白書2026）を報道経由で確認したもの。 | https://voix.jp/biz/?p=174592 |
| 市場規模と成長 | △ | 調達額は大きい（国等だけで令和6年度11兆3,728億円）が、これは契約額でありソフトの市場ではない。提案書の検査ツールの市場規模と成長率は確かめられなかった。 | https://www.chusho.meti.go.jp/keiei/torihiki/jisseki/r6.pdf |
| 競合と差別化 | △ | 案件ごとの要件照合は提案書くんPlusとNJSSがすでに提供。残る余地の候補は、様式の機械的な検査、検査記録、少額案件に合う価格。ただし2社の資料に記載がないだけで、機能がないとは確認できていない。 | https://prtimes.jp/main/html/rd/p/000000001.000175593.html |
| 技術の成熟度 | × | TRL 3〜4 相当（当方の見立て）。生成プログラムが要件を落とすか読み違えると検出できず、顧客の一番の困りごとである要件漏れを保証できない。指示追従の平均は8Bで46.3。日本語の結果と検査器の誤り率は、読んだ範囲に記載がない。アダプタは未公開。 | https://arxiv.org/pdf/2612.08326 |
| 必要な資金と期間 | △ | 既存モデルとOSSで試作はできるので small。ただし日本語の募集要項での評価データ作りと、アダプタの公開待ちまたは自前学習が要る。金額と期間は根拠がなく見積もっていない。 | https://research.ibm.com/blog/programmatic-inference-compiling-requests-into-self-verifying-programs |
| 規制・法務 | △ | 補助金の申請書類を報酬を得て代わりに作るのは行政書士の独占業務とされ、代行型は避ける必要がある。提案書は未公表の営業情報を含むため、保管と学習利用の扱いも契約で定める。個別の法的判断は専門家の確認が必要。 | https://atsoho.com/blog/gyoseishoshi-grant-application-ai-writing-compare |
| 知財とライセンス | △ | Granite 4.1 8B は Apache 2.0。ProgInf のアダプタのライセンスはブログにも論文の読んだ範囲にも記載がない。特許は調べられていない。 | https://huggingface.co/ibm-granite/granite-4.1-8b |
| 販売チャネル | △ | NJSS は案件詳細ページから提案書機能を直接起動でき、案件探しからの導線を持つ。新規参入者は行政書士、商工団体、入札支援会社などとの提携が要る（提携先は当方の案で、需要は未確認）。 | https://voix.jp/biz/?p=174592 |
| 収益性 | △ | 1案件49,800円、月74,800円（3案件）という価格の実例はある。支払い実績や継続率は確認できない。安い価格で入ると、人の確認費用が粗利を圧迫する。 | https://prtimes.jp/main/html/rd/p/000000001.000175593.html |
| 主なリスクと打ち手 | △ | 最大のリスクは「検査済み」と表示した書類に要件漏れが残ること。打ち手は、抽出した要件の一覧を人が承認する、未検査の項目を明示する、合格を保証しない、の3つ。これを入れると自動化の価値は小さくなる。 | https://research.ibm.com/blog/programmatic-inference-compiling-requests-into-self-verifying-programs |

補助金申請書を主な用途にしなかった理由: 専用ツールは月1万〜3万円程度が中心で、抜け漏れチェックを備えるものもあるとされる（https://atsoho.com/blog/gyoseishoshi-grant-application-ai-writing-compare）。また新事業進出・ものづくり補助金では、生成AIや Excel 以外の互換アプリで指定フォーマットが壊れると審査対象外になる可能性がある（https://sogyotecho.jp/news/20261117shinjigyou-monodukuri/）。

## 見直す条件

次の3つがそろえば再検討する。
1. ProgInf のアダプタが、商用利用できるライセンスで公開される。
2. 日本語の募集要項で要件の抽出漏れを測り、人の確認や大型モデルに頼む方法より優れると示せる。
3. 競合2社が様式検査を提供していないこと、少額案件の企業が払う意思を持つことを、試用や聞き取りで確かめる。

## 確かめられなかったこと

- 提案書の作成・検査ソフトの市場規模、NJSS の新機能の料金、競合の実際の検査範囲、ProgInf の特許。
- GovDash、Mellea、Guardrails AI は検索結果または IBM のブログ経由の確認で、各ページの本文は開いていない。
- 「88.2%」と「28兆円」は、入札支援を売るうるるの発表を報じた記事が出典。元の白書は未確認。
- NJSS の機能は https://a-x.inc/blog/ai-bidding-document-creation/ でも確認した。
