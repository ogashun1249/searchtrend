# iceberg2-msms-unknown-molecule-id: ICEBERG 2.0（MS/MS から未知分子の構造を推定する）の事業化検討

- 判定: **no-go**（規模の分類: small）
- 研究: "Neural Spectral Prediction for Structure Elucidation with Tandem Mass Spectrometry"（Nature Methods、MIT Coley 研ほか、2026-12-09 発表）
- 一次情報: https://news.mit.edu/2026/better-way-to-identify-unknown-molecules-1209 / プレプリント https://www.biorxiv.org/content/10.1101/2025.05.28.656653v1 / コード https://github.com/coleygroup/ms-pred
- 調査日: 2026-12-16。Nature Methods 本文（https://www.nature.com/articles/s41592-026-03376-4）は取得できず、数値は MIT News とプレプリントから取った。

## 1. 研究の中身

**何が新しいか**
- 分子の候補構造それぞれについて、タンデム質量分析（MS/MS）でどう断片化するかを深層学習で予測する。予測スペクトルと実測スペクトルの一致度で候補を順位付けする。物理・化学の知識をモデルに組み込んでいる（https://news.mit.edu/2026/better-way-to-identify-unknown-molecules-1209）。
- 2.0 版では衝突エネルギーを入力に加え、学習方法も改めた（ms-pred README: https://github.com/coleygroup/ms-pred）。
- 関連する GLACIER は 8 倍速いとされ、NeurIPS 2026 で発表された（MIT News、同上）。README には、さらに約 3 倍速い ICEBERG 2.1 も載っている。

**有用性を示す数値**
- 正解が上位 10 候補に入る割合は最大 92%。1 位で当たる割合は前の版より 15% 高い。比較相手の「最先端の商用手法」も上回ったとされるが、どの製品かは書かれていない（MIT News）。
- NIST'20 の [M+H]+ 検索で、1 位正解率は 25.1% から 40.0% に上がった（ランダム分割）。スキャフォールド分割では 22.9% から 33.5%（https://www.biorxiv.org/content/10.1101/2025.05.28.656653v1）。
  裏を返すと、1 位が正解なのは半分以下。人が確かめる作業は今後も残る。
- 実証例は 3 分野。臨床バイオマーカー（うつ病のヘルシニン、結核性髄膜炎の GABA-Arg）、環境（農薬チオファネートメチルが分解してできるカルベンダジム）、天然物（アシュワガンダのウィザノライド経路）（プレプリント、MIT News）。

**ライセンス・利用条件**
- コード（coleygroup/ms-pred）は MIT License で、商用利用もできる（https://raw.githubusercontent.com/coleygroup/ms-pred/main/LICENSE）。
- 学習済みの重みは 2 種類ある。
  - MassSpecGym で学習したもの: 公開されている。MassSpecGym データセット自体の表記も license: mit（https://huggingface.co/datasets/roman-bushuiev/MassSpecGym/raw/main/README.md 、検索結果の要約で確認。本体は開けていない）。
  - NIST'20/23 で学習したもの: NIST ライブラリのライセンスを持っている証明を送った人にだけ提供される（README）。NIST ライブラリは有償で、販売代理店経由で買う（https://chemdata.nist.gov/dokuwiki/doku.php?id=chemdata:distributors 、README からのリンク）。
- MIT が Web UI（https://iceberg-ms.mit.edu/）を公開している。PubChem の 9,142 万構造を対象に検索でき、予測スペクトルもダウンロードできる。料金と商用利用の条件はページに書かれていない。
- 特許は確認できなかった（調べた範囲で出願の情報は見つからなかった）。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 79 億ドル（2026年）、132 億ドル（2033年）、CAGR 7.6% | 質量分析の市場全体（装置・消耗品・サービス）。装置が 66.8%。ソフトウェアは別枠で示されていない | https://www.grandviewresearch.com/industry-analysis/mass-spectrometry-market |
| 27.7 億ドル（2026年）、45.7 億ドル（2031年）、CAGR 10.47% | メタボロミクス市場（装置・消耗品・ソフト・サービス）。バイオインフォマティクスのツールとサービスが 2025 年売上の 50.55%、CAGR 11.21% | https://www.mordorintelligence.com/industry-reports/global-metabolomics-market-industry |
| 113.2 億ドル（2034年）、CAGR 13.43%（見出しの値のみ） | メタボロミクス市場（調査会社は Precedence Research 系の報道発表） | https://www.biospace.com/press-releases/metabolomics-market-size-expand-11-32-bn-at-13-43-cagr-by-2034 |

- 調査会社によって数字の幅が大きい。メタボロミクス市場は、2031 年に 45.7 億ドル（Mordor）とする会社もあれば、2034 年に 113 億ドルとする会社もある。
- MarketsandMarkets も「質量分析ソフトウェア市場」のレポートを 2026 年 6 月に出している。ただし公開ページに金額は載っていない（https://www.marketsandmarkets.com/ResearchInsight/mass-spectrometry-software-market.asp）。
- **SAM（言葉で絞り込む）**: 対象は、高分解能 LC-MS/MS で非標的分析をしていて、ライブラリ照合では同定できない「未知ピーク」の構造推定に費用を払う組織に限られる。具体的には、製薬・CRO の代謝物や不純物の解析、環境分析ラボの非標的スクリーニング（例: EPA が PFAS の非標的分析に取り組んでいる https://epa.gov/system/files/documents/2024-08/20240725_ccte_pfasinrealworldsamples_vfinal.pdf ）、食品・天然物、臨床研究。
  上の表の数字のうち、ソフトウェアの中の「構造推定」機能に当たる部分は小さい。しかもこの部分は装置メーカーのソフトの一機能や、無償の学術ツールとして提供されていることが多い。SAM を金額で示せる出典は見つからなかった。

## 3. 競合と実装例

| 競合 | 提供形態・資金 | この研究を使うと何が違うか |
|---|---|---|
| SIRIUS / CSI:FingerID（Bright Giant GmbH が商用版を提供） | 学術向けは FSU Jena が無償で提供。企業向けは Bright Giant が Web サービスのサブスクリプション（Shared / Private、化合物数の上限あり・なし）で提供。構造検索の部分は独自のサービス（https://boecker-lab.github.io/docs.sirius.github.io/admins ）。価格は公開されていない | CSI:FingerID は分子フィンガープリントを予測する方式。ICEBERG は断片化スペクトルを予測する方式で、根拠となる断片を示せる。ただし両者を比べた数値は、今回見た資料には載っていなかった（プレプリントで SIRIUS は分子式の推定にだけ登場する） |
| Thermo Fisher Mass Frontier / Compound Discoverer + mzCloud | 装置メーカーのソフトとして販売（品番 B51000940、価格は非公開）。ルールベースの断片化ライブラリと mzLogic で候補を順位付けする（https://www.thermofisher.com/MassFrontier ） | 学習ベースで、衝突エネルギーにも対応する。ただし装置と一緒に導入されるソフトなので、置き換えるのは難しい |
| MS-FINDER / MS-DIAL（理研ほか） | 無償の学術ソフト（https://systemsomicslab.github.io/compms/msfinder/main.html ） | 精度が上がるとは言える。しかし無償の選択肢がすでにある |
| ICEBERG Web UI（MIT 自身） | 無償で公開されているとみられる（料金の記載なし）（https://iceberg-ms.mit.edu/ ） | **研究と同じものが無償で使える**。差を付けられるのは、秘密データをオンプレで扱えることや業務への組み込みであって、研究そのものではない |
| Matterworks | 2025 年 6 月に Series A（金額はページに記載なし）。「Large Spectral Models」を model-as-a-service で提供し、主に定量に使う（https://pulse2.com/matterworks-series-a-funding-raised-for-advancing-large-spectral-models ） | 同じく AI でスペクトルを解析する。構造推定に特化している点が違う |
| Enveda Biosciences | 累計 3.6 億ドル（2024-11 の Series C 1.3 億ドル）。メタボロミクスと ML の基盤モデルを、自社の創薬に使っている（https://businesswire.com/news/home/20241121310215/en ） | ソフトの販売ではなく創薬企業。技術の水準が高いことの証拠にはなるが、ツール市場で競合するわけではない |

**差別化の評価**: ICEBERG は MIT ライセンスでコードが公開され、作った本人たちが無償の Web UI を運営している。つまり「この研究を使えるから他と違う」とは言えない。同じことを Bright Giant や装置メーカー、他のスタートアップも自由にできる。
残るのは「秘密データを社内環境で処理する」「LIMS や装置ソフトにつなぐ」「人が確かめる作業を含めた受託」といった運用面の差だけで、研究に由来する差別化ではない。このため、ここは × と判定した。

## 4. ビジネスモデル（参考になる実例）
1. **学術向けは無償、商用はサブスクリプション（Web サービス）**: SIRIUS / Bright Giant（https://boecker-lab.github.io/docs.sirius.github.io/admins ）。払うのは製薬・CRO・受託分析会社。サーバー推論なので粗利は高い。順番は、学術で広める、論文での引用を実績にする、企業向けに Private 版を出す、の順。
2. **装置付属のソフトと有償ライブラリ**: Thermo Mass Frontier と mzCloud（https://www.thermofisher.com/MassFrontier ）や、NIST ライブラリの販売（代理店経由、https://chemdata.nist.gov/dokuwiki/doku.php?id=chemdata:distributors ）。装置を買うときに一緒に売れるので、販売チャネルが強い。
3. **モデルをサービスとして提供（MaaS）**: Matterworks（https://pulse2.com/matterworks-series-a-funding-raised-for-advancing-large-spectral-models ）。分析 1 件あたりの従量課金や、法人契約が考えられる。

小資本で入るなら、解析の受託（1 検体あたりの課金）から始めて、ツールにまとめていく形が現実的。ただし、受託分析会社や CRO 自身がこの OSS を取り込めば足りてしまう。

## 5. 提供の形（案）
1. 受託分析会社・CRO 向けの、オンプレまたはプライベートクラウド版。研究員が非標的分析で未知ピークを mgf 形式でアップロードし、候補構造と予測スペクトルの重ね合わせを報告書に貼れる形で受け取る。
2. 装置ソフト（Compound Discoverer、MS-DIAL など）のプラグインや API。解析担当者が、ライブラリで見つからなかったピークだけをまとめて投げる。
3. 環境ラボ向けの、PFAS・農薬の変化体に特化した候補データベースと予測スペクトルのパッケージ。

## 6. 技術スタック
- モデル: ICEBERG 2.0 / 2.1、GLACIER（coleygroup/ms-pred、PyTorch）
- 重み: MassSpecGym で学習したもの（公開）。NIST'23 で学習したものは、事業者と顧客の両方に NIST ライセンスが必要
- 候補構造の DB: PubChem（9,100 万構造）。分子式の推定には SIRIUS（オープンソースの部分）など
- 化学処理: RDKit、matchms などのスペクトル処理ライブラリ
- 基盤: GPU クラウドまたはオンプレの GPU サーバー。データの持ち出しを嫌う顧客向けにコンテナで配布
- 入力: 装置ベンダーの生データを mzML / mgf に変換（ProteoWizard など）

## 7. 規模の分類: small
OSS と公開の重み、GPU サーバーがあれば、数人・数千万円の規模で MVP は作れる。工場や専用ハードウェア、規制当局の承認は要らない（臨床診断に使う場合を除く）。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | ライブラリ照合で同定できない未知ピークの構造推定は、メタボロミクス・環境・臨床で共通する課題で、実証例も複数ある | https://www.biorxiv.org/content/10.1101/2025.05.28.656653v1 |
| 市場規模と成長 | △ | 質量分析は 79 億ドル（2026年）、CAGR 7.6%。メタボロミクスは 27.7 億ドル（2026年）、CAGR 10.5%。ただし構造推定ソフトの部分は小さく、金額で示せない | https://www.grandviewresearch.com/industry-analysis/mass-spectrometry-market , https://www.mordorintelligence.com/industry-reports/global-metabolomics-market-industry |
| 競合と差別化 | × | コードは MIT ライセンスで公開、作者が無償の Web UI を運営、SIRIUS の商用版や装置メーカーのソフトもある。研究から来る差別化が言えない | https://github.com/coleygroup/ms-pred , https://iceberg-ms.mit.edu/ , https://boecker-lab.github.io/docs.sirius.github.io/admins |
| 技術の成熟度（TRL） | △ | TRL 5〜6 程度。実サンプルで実証済みで、Web UI も動いている。ただし 1 位正解率は 33〜40% で、専門家の確認が前提 | https://www.biorxiv.org/content/10.1101/2025.05.28.656653v1 |
| 必要な資金と期間 | ○ | OSS をもとに、数人・半年〜1年で MVP を作れる見込み（推定。出典なし） | |
| 規制・法務 | △ | 研究用・環境分析なら規制は軽い。臨床診断に使うと医療機器（SaMD）の論点が出る。患者検体を扱えば個人情報の扱いが要る | |
| 知財とライセンス | △ | コードは MIT ライセンスで使える。一方で独占はできない。NIST で学習した重みは NIST ライセンスの保有が条件 | https://raw.githubusercontent.com/coleygroup/ms-pred/main/LICENSE , https://github.com/coleygroup/ms-pred |
| 販売チャネル | △ | 装置メーカーが販売網を握っている。独立系が入るには、学会・論文での実績づくりかプラグイン連携が要る | https://www.thermofisher.com/MassFrontier |
| 収益性（単価・継続性） | △ | 法人向けサブスクリプションの前例はある（Bright Giant）が、価格は公開されていない。無償の代替があるので単価は上げにくい | https://boecker-lab.github.io/docs.sirius.github.io/admins |
| 主なリスクと打ち手 | △ | リスクは、作者側の無償サービスや既存ベンダーが取り込むこと。打ち手は、オンプレ・GxP 対応や分野特化 DB（PFAS など）で運用面の価値を出すことだが、研究由来の優位ではない | https://iceberg-ms.mit.edu/ |

**結論**: 課題が本物であることは確かめられた。しかし研究そのものが MIT ライセンスで公開され、作者が無償の Web UI を運営し、商用には SIRIUS / Bright Giant や装置メーカーがいる。「この研究を使うと何が違うか」を出典で言えないので、「競合と差別化」が × となり、原則に従って **no-go** とした。
受託分析や、オンプレへの組み込みといったサービス事業としてなら成り立つ余地はある。ただしそれは、この研究に基づく新規事業とは別の話である。
