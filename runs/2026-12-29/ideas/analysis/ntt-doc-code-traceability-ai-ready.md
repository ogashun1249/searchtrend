# 設計書とコードの食い違いを AI 活用の前に洗い出す事業（NTT）の検討

判定: **no-go**（規模: small）

設計書とコードの食い違いに困る企業は多いが、同じ作業の診断を ROUTE06 が2026年12月8日に始めており、無料の OSS もあり、NTT 自身もサービス化を視野に入れている。NTT の80%は意図的に埋めた41件の検出率で、誤検出の件数も手法の詳細も公表されておらず、再現して差別化に使える根拠がない。既存のものでは足りない顧客を出典つきで特定できなかったため、「競合と差別化」と「技術の成熟度」を×とし no-go。

## 1. 研究の中身

NTT が2026年10月23日に発表した。仕様書・設計書・コード・テストの対応関係を自動で整理し、食い違いや記載漏れを検出・補完する技術と、足りないテストを補う技術の2つからなる（https://group.ntt/jp/newsrelease/2026/10/23/261023a.html）。

- 新しい点: 文章と機能の関連に応じて分割の細かさを変え、前工程の要点から後工程の情報を復元して、情報量をそろえてから対応を判定する（https://group.ntt/jp/newsrelease/2026/10/23/261023a.html）。
- 食い違いの検出: 埋め込んだ41件のうち、従来の RAG は11件（27%）、提案手法は33件（80%）を検出した（https://group.ntt/jp/newsrelease/2026/10/23/261023a.html）。
- テストの生成: 埋め込んだ6件のバグのうち4件（67%）を検出し、別に潜在バグを3件見つけた。仕様書等から生成 AI で直接テストを作った場合は、これらを検出できなかった（https://group.ntt/jp/newsrelease/2026/10/23/261023a.html）。
- 書かれていないこと: 誤って食い違いと報告した件数、使ったモデル、RAG の設定、論文やコードの所在は発表に見当たらない。
- 比較の注意: 発表は人のレビューの平均68%という既存研究も挙げるが、条件が違い単純な比較はできないと NTT 自身が断っている（https://group.ntt/jp/newsrelease/2026/10/23/261023a.html）。
- 今後: 実案件への適用はこれから。NTT の事業会社の長期運用システムで検証し、SIer や情報システム部門向けのサービス化も視野に入れる（https://cloud.watch.impress.co.jp/docs/news/2150437.html）。
- ライセンス: 手法の提供条件と特許は確認できなかった。評価に使ったサンプルアプリ ATRS は Apache License 2.0（https://raw.githubusercontent.com/Macchinetta/atrs/master/LICENSE.txt）。

### 評価実験の中身

**1. NTT トレーサビリティ解析技術の予備実験（ATRS、誤り41件）**

- 問題: サンプルアプリ ATRS の仕様書・設計書・コードを入力し、設計書に意図的に埋め込んだ41件の誤り（仕様書やコードとの矛盾、抜け漏れなど）を検出できるかを測る。
- 比べた条件: 検出の手法を変えた。従来手法は関連する文書を検索して参照する RAG（11件、27%）、提案手法は成果物間の対応関係を構造化して照らし合わせる（33件、80%）。使ったモデル、プロンプト、RAG の設定は発表に書かれておらず、手法以外の条件がそろっていたかは確認できない。
- 原文: 「設計書に意図的に埋め込んだ41件の誤り（仕様書、コードとの矛盾、抜け漏れなど）を対象に、誤りを検出できるかを評価しました。」（https://group.ntt/jp/newsrelease/2026/10/23/261023a.html）
- 用途との一致: partial。設計書とコードの食い違いを探す作業は同じだが、誤りは人が埋め込んだもので対象は約32 KSLOC のサンプルアプリ1つであり、長年の改修で自然に生じた食い違いや誤検出の量は測っていない（少なくとも発表に記載がない）。

**2. CASCADE のベンチマーク（RQ1、Java の71件の不整合と814件の整合）**

- 問題: Java のメソッドとその文書（Javadoc など）の組を入力し、両者が食い違っているかどうかを答える二値分類。
- 比べた条件: 同じ組に対して検出の手法を変えた。汎用 LLM への質問（メソッドと文書だけを渡す条件と、クラス全体も渡す条件）、その4回答の多数決、既存の専用モデル（DocChecker、C4RLLaMA）、文書からテストとコードを生成して実行で確かめる CASCADE。
- 原文: 「a novel dataset of 71 inconsistent and 814 consistent code-documentation pairs drawn from open-source Java projects」（https://arxiv.org/html/2604.19400）
- 用途との一致: partial。文書とコードの食い違いを判定する点は同じだが、メソッド単位の英語の説明が対象で、業務システムの設計書や複数の工程にまたがる対応付けは扱わない。

CASCADE の結果は、検出率だけでは実用性を判断できないことを示す。不整合と整合を半々にした条件で、4回答のうち1つでも不整合とした組を拾う方式は再現率0.81だが適合率は0.54、CASCADE は適合率0.88だが再現率は0.21だった（https://arxiv.org/html/2604.19400）。NTT の80%にも誤検出の数字が要るが、公表されていない。作業もデータも違うため、両者の数値は直接比べられない。

## 2. 市場

| 出典 | 範囲 | 数字 |
|---|---|---|
| IDC Japan（https://it.impress.co.jp/articles/-/28987） | 国内 IT モダナイゼーションサービス | 2025年 1兆3044億円、2030年予測 2兆1234億円、年平均10.2%成長 |
| デロイト トーマツ ミック経済研究所（https://atmarkit.itmedia.co.jp/ait/articles/2511/25/news046.html） | 国内レガシー＆オープンレガシーの移行・刷新 | 2024年度 1兆3943億円、2029年度予測 2兆2450億円、年平均10.0%成長 |

経済産業省の委員会の調査では、ユーザー企業の61%がレガシーシステムを保有し、システムの仕様を可視化していない企業は41%（n=304）だった（https://www.ipa.go.jp/disc/committee/begoj90000002xuk-att/legacy-system-modernization-committee-20250528-report.pdf）。

研究がそのまま取れる市場（SAM）は、設計書が残っていて、かつコードとずれている業務システムの、改修や移行の前の診断に限られる。設計書がない場合はコードからの復元が必要になり、別の競合がいる。この範囲の金額を示す出典は見つからなかった。

## 3. 競合と実装例

- **ROUTE06 レガシーシステム診断サービス**（https://atmarkit.itmedia.co.jp/ait/articles/2612/09/news030.html）: 設計書とコードを突き合わせ、乖離一覧と設計書・コード対応表を納品する同じ作業のサービス。NTT の手法は公開されておらず、これより精度が高いと言える比較もない。
- **NTT（自社でのサービス化を視野）**（https://cloud.watch.impress.co.jp/docs/news/2150437.html）: 研究の持ち主。グループ内の長期運用システムで検証し、SIer や情報システム部門向けのサービス化も視野に入れると述べており、後から同じ手法で入る側に優位がない。
- **spec-code-ai-reviewer（OSS、MIT）**（https://note.com/techsenichiya/n/n14e742f25fa4）: Excel の設計書とコードを LLM で突き合わせる無料の道具。研究は対応関係を先に構造化する点が違うが、同じ条件での比較はない。
- **CoDD（codd-dev、OSS、MIT）**（https://pypi.org/pypi/codd-dev/json）: 要件・設計・コード・テストのつながりの地図を作り、既存のコードから設計書を復元して実際との差を一覧にすると説明する。構造化という発想も近い。
- **富士通 Fujitsu Application Transform**（https://cloud.watch.impress.co.jp/docs/news/2097465.html）: コードから設計書を作り直すサービス。既存の設計書との食い違いの検出は、開いた記事には書かれていない。
- **プライム・ストラテジー Magatama.AI for ソースコード管理・ドキュメント管理**（https://it.impress.co.jp/articles/-/27323）: ローカル環境の LLM でコードと仕様書を解析する。2026年以降の提供予定と発表。食い違いの検出が機能に含まれるかは記事からは分からない。
- **Jitera**（https://atmarkit.itmedia.co.jp/ait/articles/2607/16/news047.html）: コードと文書を連携して AI に渡す基盤で、カプコンが採用。食い違いの検出精度は開いた記事に書かれていない。
- **CoreStory（米国、シリーズ A 3200万ドル）**（https://siliconangle.com/2025/10/28/corestory-raises-32m-help-companies-modernize-legacy-code-ai/）: 古いコードから文書を生成する。既存の設計書との照合が中心ではない。

最も近いのは ROUTE06 で、132項目で評価し、最短1週間で納品する（https://it.impress.co.jp/articles/-/30090）。先着3社は税別50万円で、30万ステップ以内が対象（https://atmarkit.itmedia.co.jp/ait/articles/2612/09/news030.html）。学術側でも、要件とコードの対応付けを LLM で行う R2Code が2026年4月に公開されており（https://arxiv.org/html/2604.22432）、発想自体は NTT だけのものではない。

### 参入の余地として調べた切り口

- **閉域で動かしたい顧客**: 金融では外部に送らない環境への需要がある。NTT データ先端技術は、閉域のローカル LLM で設計書の整合性チェックを検証した（https://it.impress.co.jp/articles/-/29233）。これは設計書がルールに沿うかの確認で、コードとの突合ではないため、空白が残る可能性はある。ただし、そこに費用を払う顧客を示す出典は見つからなかった。
- **小規模なシステム**: ROUTE06 の特別価格は30万ステップ以内が対象で、設計書が一部だけでも受ける（https://atmarkit.itmedia.co.jp/ait/articles/2612/09/news030.html）。小規模が取り残されているとは言えない。
- **継続監視**: CoDD が、コードの変更で古くなった設計書を示す機能を MIT ライセンスで提供すると説明している（https://pypi.org/pypi/codd-dev/json）。

いずれも「誰が、なぜ既存のものでは足りないのか」を出典つきで言えない。

## 4. ビジネスモデル

- 参考例1: ROUTE06 の刷新サービスは、30万ステップ規模で診断150万円、設計・実装・受入テスト2000万円から、内製化支援600万円（税別、https://it.impress.co.jp/articles/-/30159）。診断を入口にして、金額の大きい後工程につなぐ形である。
- 参考例2: 富士通は設計書の生成を SaaS で提供する（https://cloud.watch.impress.co.jp/docs/news/2097465.html）。価格は確認できなかった。

払うのは情報システム部門か保守会社。粗利は、LLM の利用料よりも、検出結果を人が確かめる時間で決まると見る（推定）。始めるなら、固定範囲の診断、保守会社との提携、継続監視の月額の順になるが、後工程を持たない事業者は単発の診断にとどまりやすい。

## 5. 提供の形

- 保守会社が改修案件の前に使う診断サービス（食い違いの一覧と該当箇所を納品）
- 情報システム部門が閉域内で動かす検査ツール
- 変更のたびに設計書への影響を示す、リポジトリ連携の継続監視

## 6. 技術スタック

- LLM（クラウド API、または閉域向けの公開重みモデル）
- コードの構文解析（tree-sitter など）と呼び出し関係の抽出
- Excel・Word の設計書を構造化する変換処理
- 要件・設計・コード・テストの対応を持つグラフまたは関係データベース
- 食い違いの候補をテスト実行と人の確認で絞る仕組み
- 正解つきの評価用データ（誤検出も測れるもの）

## 7. 規模の分類

`small`。公開の LLM と OSS を組み合わせれば、工場や専用の設備なしに数人で試作できると見る（推定）。難しいのは開発費ではなく、実案件のデータと差別化である。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 経済産業省の委員会の調査では、ユーザー企業の61%がレガシーシステムを保有し、システムの仕様を可視化していない企業が41%（n=304）。ROUTE06 の調査では設計書が全て最新と答えた企業は39.6%（売り手による調査である点に注意）。 | https://www.ipa.go.jp/disc/committee/begoj90000002xuk-att/legacy-system-modernization-committee-20250528-report.pdf |
| 市場規模と成長 | ○ | 国内のモダナイゼーション市場は1兆円を超え、2社とも年10%程度の成長を見込む。ただし突合だけの市場規模を示す出典は見つからない。 | https://it.impress.co.jp/articles/-/28987 |
| 競合と差別化 | × | 同じ作業の診断が2026年12月に始まり、無料の OSS もあり、研究の持ち主もサービス化を視野に入れる。既存のものがあるだけでは×にしないが、閉域・小規模・継続監視のどの切り口でも、既存では足りない顧客を示す出典を見つけられず、参入の余地を具体的に言えない。 | https://atmarkit.itmedia.co.jp/ait/articles/2612/09/news030.html |
| 技術の成熟度 | × | TRL 3〜4 程度（発表内容からの推定）。サンプルアプリ1つの予備実験で、実案件での検証はこれから。誤検出の件数と手法の詳細が公表されておらず、第三者が80%を再現できる見通しが立たない。 | https://group.ntt/jp/newsrelease/2026/10/23/261023a.html |
| 必要な資金と期間 | △ | 試作は公開の LLM と OSS で数人でも作れると見るが（推定）、正解つきの実案件データを集めて誤検出を測る費用と期間が読めない。 | 推定 |
| 規制・法務 | △ | 顧客の設計書とソースコードという機密を預かる。ROUTE06 は NDA を結び、金融では外部に送らない閉域環境が求められる例がある。医療機器や電波法には当たらないと見る（推定）。 | https://it.impress.co.jp/articles/-/29233 |
| 知財とライセンス | △ | ROUTE06 は業務フローから設計書までを構造化データとして関連付ける技術の特許（第7825910号）を持つと報じられ、抵触の調査が要る。NTT の特許と外部への提供条件は確認できていない。評価に使った ATRS は Apache License 2.0。 | https://atmarkit.itmedia.co.jp/ait/articles/2612/09/news030.html |
| 販売チャネル | △ | 売り先は情報システム部門と保守会社だが、移行まで請け負う大手や ROUTE06 は既に入口を持つ。小さな新規参入者が機密のコードを預かる信用を得る道筋が要る。 | https://it.impress.co.jp/articles/-/30159 |
| 収益性 | △ | ROUTE06 の価格の目安は診断150万円に対し、設計・実装・受入テストが2000万円から。診断は単発で、金額の大きい後工程を持たない事業者は継続の売上を作りにくい（後半は推定）。 | https://it.impress.co.jp/articles/-/30159 |
| 主なリスクと打ち手 | △ | 誤検出が多いと確認の手間が増える。打ち手は、テスト実行で裏づけの取れた食い違いだけを報告すること。ただし CASCADE では適合率0.88と引き換えに再現率が0.21に下がった。 | https://arxiv.org/html/2604.19400 |

### 判定を見直す条件

- NTT が論文、誤検出の件数、または外部への提供条件を公表する。
- 閉域でコードと設計書を突き合わせたい顧客が、既存のサービスを使えない理由とともに確認できる。
- 自然に生じた食い違いを含む実案件で、検出率と誤検出の両方を測れる。

## 確かめられなかったこと

- NTT の手法の詳細、誤検出の件数、特許、提供条件。
- ROUTE06 の特許の請求範囲と、診断の精度。
- ROUTE06 の診断サービスの通常価格（個別見積もり。上の150万円は刷新サービスの中の診断の目安）。
- 富士通、Jitera の価格。
- OSS 2つの実際の精度（説明文を読んだだけで、動かしていない）。

## 出典

- https://group.ntt/jp/newsrelease/2026/10/23/261023a.html
- https://cloud.watch.impress.co.jp/docs/news/2150437.html
- https://arxiv.org/html/2604.19400
- https://arxiv.org/html/2604.22432
- https://www.ipa.go.jp/disc/committee/begoj90000002xuk-att/legacy-system-modernization-committee-20250528-report.pdf
- https://atmarkit.itmedia.co.jp/ait/articles/2612/09/news030.html
- https://it.impress.co.jp/articles/-/30090
- https://it.impress.co.jp/articles/-/30159
- https://it.impress.co.jp/articles/-/29070
- https://atmarkit.itmedia.co.jp/ait/articles/2612/25/news047.html
- https://it.impress.co.jp/articles/-/28987
- https://atmarkit.itmedia.co.jp/ait/articles/2511/25/news046.html
- https://cloud.watch.impress.co.jp/docs/news/2097465.html
- https://it.impress.co.jp/articles/-/27323
- https://note.com/techsenichiya/n/n14e742f25fa4
- https://pypi.org/pypi/codd-dev/json
- https://it.impress.co.jp/articles/-/29233
- https://siliconangle.com/2025/10/28/corestory-raises-32m-help-companies-modernize-legacy-code-ai/
- https://atmarkit.itmedia.co.jp/ait/articles/2607/16/news047.html
- https://raw.githubusercontent.com/Macchinetta/atrs/master/LICENSE.txt
