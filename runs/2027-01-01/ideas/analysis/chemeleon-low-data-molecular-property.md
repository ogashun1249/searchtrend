# chemeleon-low-data-molecular-property — 参入の検証

対象研究: Deep learning foundation models for low-data regimes from classical molecular descriptors（CheMeleon）
発表元: MIT 化学工学科（William H. Green 研究室）＋ BASF SE / 掲載 Journal of Chemical Information and Modeling 2026-09-14、MIT News 2026-11-06
一次情報: https://news.mit.edu/2026/how-to-predict-molecule-behavior-with-scant-data-1106 、論文プレプリント https://arxiv.org/abs/2506.15792 （arXiv:2506.15792v2、2026-02-09、License: CC Zero）

---

## 1. 研究の中身

### 何が新しいか

- 事前学習の「答え」に実験値や量子計算の値ではなく、化学者が長年かけて定義した**計算で正確に出せる記述子**を使った点。PubChem から無作為に選んだ100万分子について Mordred で 1,613 個の記述子を計算し、それを D-MPNN（有向メッセージパッシング型のグラフニューラルネット）に予測させて事前学習している（https://arxiv.org/abs/2506.15792 、本文 2.1・3.1）。論文は「Unlike conventional pre-training approaches that rely on noisy experimental data or biased quantum mechanical simulations, CheMeleon utilizes low-noise molecular descriptors」と書く（要旨）。
- 規模は約1,000万パラメータ（"𝒪(10M) parameter foundation model"、要旨）。事前学習後の記述子予測の test RMSE は、各記述子を平均0・分散1に揃えたうえで 0.14（本文）。
- 下流タスクでは、事前学習した D-MPNN の重みを初期値にし、全結合層だけ新しくして全体を微調整する（本文 3.1）。Chemprop 2.2.0 以降に組み込まれ、重みは自動ダウンロードされる（本文 Data Availability）。
- 研究者自身が「学習データが 𝒪(1,000) 件以下の低データ領域では深層学習が古典的手法（Random Forest など）に負ける」という既知の弱点を出発点に置いている（本文 1）。つまり**売り物は精度一般ではなく「データが少ない時の精度」**である。

### 評価実験の中身

根拠の中心にする実験は論文の2つのベンチマーク一式（合計58データセット）。原典（arXiv:2506.15792v2 本文）を読んで確認した。

**(a) Polaris / TDC ベンチマーク（28件）**

- 何を入力し何を答える問題か: 入力は分子1つの構造（SMILES）。出力はそのデータセットが定める物性値（溶解度、生理学的性質 physiology、生物物理 biophysics など）の回帰または分類。評価指標はデータセットごとに異なり、0〜1（1が最良）に揃えてある。「For this study, we selected a set of 28 unique benchmarks covering relevant targets such as solubility, physiology, and biophysics from both Polaris and TDC.」（本文 3.2）。テスト集合はデータ作成者が決めた固定のものを使う（「For all benchmarks, we use a single fixed test set as defined by the original dataset creators.」本文 3.4）。
- 何を変えて比べたか: 学習データとテスト集合は全モデル共通にしたうえで、**モデル（分子の表し方）だけを7通り**に変えた。CheMeleon（PubChem 100万分子＋Mordred 記述子で事前学習した D-MPNN）／Chemprop（同じ D-MPNN を乱数初期値から学習。事前学習の効果だけを見るための対照：「A standard D-MPNN initialized with random weights. This model serves as a direct baseline to evaluate the impact of our pre-training methodology on the same core architecture.」本文 3.3）／Random Forest（Morgan count フィンガープリント 2048次元・半径2 ＋ RDKit の物理化学記述子）／fastprop（Mordred 記述子を直接入れた浅い全結合）／minimol（Graphium LargeMix で多タスク事前学習した GNN）／MoLFormer（SMILES 11億件で学習した言語モデル）／MolCLR（対照学習の GNN）。乱数seedを変えた5回の繰り返しで Tukey HSD 検定（α=0.05）を行い、最良およびそれと区別できないモデルを「勝ち」と数える。**どのモデルもハイパーパラメータ最適化は行っていない**（「we do not perform hyperparameter optimization for any model on any benchmark dataset」本文 3.2）。
- 結果: CheMeleon 21勝/勝率75%、minimol 20勝/71%、RF 19勝/68%、MoLFormer 39%、fastprop 36%、Chemprop 32%、MolCLR 14%（表1）。
- 用途との一致: **partial**。溶解度など「分子構造から物性を当てる」作業そのものは、考えている用途（次に合成・試験する分子の絞り込み）と同じ。ただしベンチマークの中身は創薬寄り（溶解度・ADMET・生理学的性質）で、素材や化粧品で欲しい粘度・耐熱性・色などは評価に入っていない。
- 注意: 2位の minimol との差は21勝対20勝で、論文も「CheMeleon narrowly outperforms the next best model minimol on this subset of benchmarks」と書いている（本文 2.2）。「深層学習が古典的手法に勝った」ことは言えるが「圧勝」ではない。

**(b) MoleculeACE ベンチマーク（30件のアッセイ）**

- 何を入力し何を答える問題か: 入力は分子構造（SMILES）、出力は ChEMBL に収録された特定の生体標的に対する生物活性値（効力）の回帰。小さな構造変化で活性が急落する「activity cliff」を含む点が難しさの中心（本文 3.2）。
- 何を変えて比べたか: Polaris で上位だった3モデル（CheMeleon、RF、minimol）を同じ分割で比較。分割は MoleculeACE 原論文のやり方に従い、**化学シリーズ単位でまるごと訓練側かテスト側かに振り分ける**（「van Tilborg et al. partition these chemical series in whole into either training or testing sets.」本文 3.2）。テスト集合全体と cliff 分子だけの部分集合で RMSE を出し、5分割交差検証と片側t検定（α=0.05）で cliff と非 cliff の差を見る。
- 結果: テスト集合全体で CheMeleon 29勝/30（勝率97%）、RF 15勝（50%）、minimol 12勝（40%）。cliff 分子だけでは CheMeleon 30勝/30（100%）、RF 20勝（67%）（表2）。
- 用途との一致: **partial**。創薬・農薬のように「標的タンパクへの活性を少ない実測から当てる」用途には同じ作業。素材・化粧品の物性予測とは測っている対象が違うので、素材用途の根拠には使わない。

**(c) kNN プロービング（ToxCast、参考）**

ToxCast（米EPA の in vitro スクリーニングデータ）の難しい20エンドポイントで、CheMeleon の埋め込みが Morgan フィンガープリント等より read-across（類似物質からの推定）に向くかを balanced accuracy 等で確認している（本文 3.5）。図の数値は本文に出ていないため、ここでは補助情報として扱い、判定の中心根拠にはしない。

**実験で変えていないこと（効果の理由にしてはいけないこと）**: 微調整時のハイパーパラメータ最適化、マルチタスク学習（論文は単タスクのみ、本文 3.2）、素材・化粧品系の物性データ、日本語の運用環境。これらは実験条件に入っていないので、「だから効く」とは書かない。

### ライセンス・特許・利用条件

- 論文本文: 「CheMeleon is open source, permissively licensed, and readily accessible via the Chemprop machine learning package」（本文 2.5）。
- 実際のファイルで確認した範囲:
  - Chemprop 本体: MIT License（https://raw.githubusercontent.com/chemprop/chemprop/main/LICENSE.txt 、"MIT License / Copyright (c) 2024 The Chemprop Development Team"）
  - CheMeleon のリポジトリ: MIT License（https://raw.githubusercontent.com/JacksonBurns/chemeleon/main/LICENSE 、"MIT License / Copyright (c) 2025 Jackson Burns"）
  - 記述子計算の mordredcommunity: BSD 3条項（https://raw.githubusercontent.com/JacksonBurns/mordred-community/main/LICENSE ）
  - 事前学習データの出どころ PubChem は米NIH が無償公開するデータベース（MIT News に記載）
- 未確認: Zenodo に置かれた**学習済み重み（10.5281/zenodo.15426600）そのものに付いているライセンス表示**。Zenodo が 429/403 を返して取得できなかった（2027-01-01 時点）。商用提供の前に重みのライセンスを必ず現物で確認する必要がある。MIT の特許の有無も未確認。

---

## 2. 市場

| 数字 | どの市場か | 出典 |
|---|---|---|
| 2030年に世界 7兆2,000億円、国内 6,000億円（2050年には世界74兆5,000億円、国内6兆4,900億円と予測） | 「AI・データ駆動型材料開発（MI）」＝材料開発プロセスに適用される AI データ解析システムへの**投資額ベース**。化学・半導体・電池・製薬など材料開発を中核とする産業が対象（矢野経済研究所、2026-10-28 プレスリリース No.4179） | https://www.yano.co.jp/press-release/show/press_id/4179 |
| 2025年 1億7,040万ドル → 2030年 4億1,040万ドル、CAGR 19.2% | 「material informatics」市場（素材種別・エンドユーザー・地域で区分した製品/サービス売上ベース）。MarketsandMarkets、2025-03-03 公表 | https://www.prnewswire.co.uk/news-releases/material-informatics-market-worth-410-4-million-in-2030---exclusive-report-by-marketsandmarkets-302389751.html |
| 2025年度の企業の研究費: 医薬品製造業 1兆7,683億円（企業全体の9.6%）、化学工業 1兆767億円（5.9%、うち「その他の化学工業＝化粧品・歯磨等」2,953億円）。医薬品製造業は売上高研究費比率10.97%で製造業最高 | 日本国内の産業別研究開発費（官公庁統計）。総務省統計局「2026年（令和8年）科学技術研究調査 結果の概要」表2-2・表2-3 | https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf |

**2社の数字が大きく違う理由**: 矢野経済研究所は「材料開発に適用される AI システムへの投資額」全体（自律実験室や生成モデル、社内の研究開発投資を含む）を数えており、MarketsandMarkets は MI の**ソフト／サービスの売上**を数えている。桁が3〜4つ違うので、どちらも「この額が取れる市場」ではなく、**上限の目安としてしか使えない**。事業計画には下の SAM の考え方を使う。

**研究がそのまま取れる市場（SAM）の絞り込み（言葉で）**

CheMeleon が実験で優位を示したのは「分子1つの構造から、実測が数十〜千件程度しかない物性・活性を当てる」問題（上の 1(a)(b)）。したがって取れるのは、

- 分子構造が描ける**低分子**を扱い（高分子の組成・配合やプロセス条件が主役の開発は対象外。そこは MI-6 などの実験計画 SaaS の領域）、
- 自社の実測データが**数十〜千件規模**しかなく（数万件あるなら自前の RF で足りる）、
- 専任のデータサイエンティストがいない、国内の創薬ベンチャー・農薬・機能性化学・化粧品原料の研究部門

という層。上の官公庁統計でいえば医薬品製造業（1兆7,683億円）と化学工業（1兆767億円）の研究費のうち、候補分子の絞り込みに関わるごく一部が母数になる。母数の金額は推計の根拠がないので数字は作らない。

---

## 3. 競合と実装例

| 企業・製品 | 提供形態・資金 | この研究を使うと何が違うか |
|---|---|---|
| MI-6（実験計画 SaaS「miHub」）<br>https://thebridge.jp/2023/05/mi-6-series-a-round-funding | 国内の素材産業向け SaaS。2023-05 にシリーズA 6.5億円（JAFCO リード）、累計約14億円。上場企業を含む化学・素材関連100社超、200プロジェクト超で利用。ノーコード GUI＋データサイエンス出身者によるカスタマーサクセス | miHub の中心は配合・プロセス条件の**実験計画**（記事では素材開発を「料理やカクテル」に例えている）。CheMeleon は**分子構造そのもの**から物性・活性を当てる経路で、低分子（医薬・農薬・化粧品原料）の候補選別という別の入口。両者は代替ではなく隣接 |
| Matlantis（Preferred Computational Chemistry、PFN＋ENEOS）<br>https://monoist.itmedia.co.jp/mn/articles/2107/07/news047.html | 汎用原子レベルシミュレーターを Web ブラウザの SaaS で提供。価格は顧客ごとの見積で非公開、無償利用期間や価格を抑えた試用版を用意 | Matlantis は物理（第一原理計算の代替）で性質を計算する。CheMeleon は**自社の実測値を少数だけ与えて当てにいく**ので、計算で出せない実験依存の物性（活性・毒性など）を扱える |
| Schrödinger LiveDesign ML<br>https://www.schrodinger.com/platform/products/livedesign-ml/ | 創薬向けの大企業向け統合プラットフォーム。「deploying and maintaining advanced machine learning models」「modern cloud infrastructure to model hundreds of properties and make millions of predictions」とあり、中央データリポジトリと一体で提供。価格非公開（Request a Demo） | 既存の中央データ基盤を前提にした重い導入。研究部門が CSV を数百行持っているだけの段階では過大。CheMeleon を使う側は「CSV を入れたら予測が出る」まで軽くできる |
| Chemprop / CheMeleon（OSS 本体）<br>https://github.com/JacksonBurns/chemeleon | MIT License、無料。Chemprop 2.2.0 以降で重みを自動取得 | 競合であると同時に原材料。無料で手に入るので、**価値はモデルではなく運用**（データ整形、外れ値・適用範囲の判断、交差検証の設計、日本語での報告、オンプレ／秘密保持）に置く必要がある |

**参入の余地（誰が、なぜ既存のもので足りないのか）**

- 2027-01-01 時点の英語・日本語の検索では、CheMeleon を前面に出した商用サービスは見つからなかった（研究自体の査読通過が2026-09、MIT News が2026-11と新しい）。MIT News によれば、OpenADMET の予測コンテストで上位20件中9件が CheMeleon を使い、ある製薬企業は「物性をモデル化する時はまず CheMeleon から始めること」を全社方針として通知したという（Green 教授の証言）。**実務で効くことは認知済みなのに、売り物として包んだ事業者がいない**という状態。
- 足りないと言える顧客: 日本の創薬ベンチャー・農薬・機能性化学・化粧品原料の研究部門のうち、(1) データサイエンス専任がいない、(2) 実測が数百件しかなく Schrödinger 級の基盤を入れる段階にない、(3) 配合でなく分子構造を扱うので MI-6 型の実験計画 SaaS とは守備範囲が合わない、という層。総務省「令和8年版 情報通信白書」は、日本企業の生成AI 業務利用率は86.4%に達した一方、業務類型別では「議事録・メール作成補助」が約7割で最多、米中と比べ日本は「未導入」「わからない」の回答が多く、米中では特に「研究・商品開発」で効果実感が高い傾向、としている（https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121130.html ）。研究開発業務への AI 適用が日本で遅れていること自体が、裏返せば伴走型サービスの余地になる（ただし「遅れている＝買う」ではない点は下のリスク参照）。
- 差別化の中身: ①低データ（数十〜千件）に特化した前処理・適用範囲・検証の型、②日本語での結果説明と社内説明用レポート、③顧客の分子構造を外に出さないオンプレ／VPC 実行、④既存の実験記録 CSV にそのまま足せる導線。モデルの新しさ単体ではなく、この組み合わせで勝負する。

---

## 4. ビジネスモデル

参考になる実例:

1. **ノーコード SaaS 月額＋カスタマーサクセス（MI-6 miHub）** — https://thebridge.jp/2023/05/mi-6-series-a-round-funding 。研究開発者が使うツールを月額で売り、データサイエンス出身者が伴走する。週次ウェビナーでリードを取る販売の型も併記されている。
2. **SaaS＋個別見積＋無償試用（Matlantis / PFCC）** — https://monoist.itmedia.co.jp/mn/articles/2107/07/news047.html 。価格は顧客ごとの見積で非公開、一時的な無償利用や廉価な試用版で入り口を下げる。研究用ソフトで一般的な売り方。
3. **オープンウェイト＋商用サポート（Chemprop/CheMeleon は MIT License で無料）** — https://github.com/JacksonBurns/chemeleon 。モデルを無料で配ったままにして、導入・検証・運用で課金する形。

誰がいくら払うか・粗利・立ち上げの順番（価格は当社の想定であり、出典のある数字ではない）:

- 払うのは研究部門の予算を持つ研究所長・開発部長。買うのは「自社データでちゃんと効くかの検証レポート」と「社内の誰でも回せる状態」。
- 粗利: モデルは無料、微調整は GPU 1枚で数十分〜数時間の規模なので、原価はクラウド費と人件費。立ち上げ期は人件費比率が高く（検証や解釈の説明が必要）、テンプレート化が進むほど粗利が上がる構造。
- 順番: ①有償 PoC（1社あたり数百万円規模、自社データでの後ろ向き検証＋前向き検証の設計）→ ②月額の予測ツール（CSV 投入→予測・不確かさ・適用範囲の表示）→ ③月額の運用支援（データが増えるたびの再学習と性能監視）。②だけを単体で売ろうとすると OSS が無料なので値段が付きにくい。

---

## 5. 提供の形

1. **Web アプリ（研究者向け）**: 研究者が実験記録の CSV（SMILES と実測値）をドラッグして投入すると、交差検証の成績、予測値、不確かさ、適用範囲外の警告、「次に試すと情報が増える分子」の並び替えが出る。使う場面は週次の実験計画会議の前。
2. **オンプレ／顧客 VPC 配布版（コンテナ）**: 分子構造を社外に出せない企業向けに、同じ機能を顧客環境で動かす。情シス・知財部門の承認を取りやすくする目的。CheMeleon が MIT License であることが前提条件（上の 1 参照、重みのライセンスは要確認）。
3. **API／既存システムへのプラグイン**: ELN（電子実験ノート）や社内の化合物登録システムから予測を呼べるエンドポイント。登録と同時に予測値が付く運用。

---

## 6. 技術スタック

- モデル: CheMeleon 学習済み重み（Chemprop 2.2.0 以降から自動取得、MIT License）、比較用に Random Forest（scikit-learn＋Morgan count フィンガープリント）を必ず同時に回す（論文でも RF は勝率68%の強いベースライン）
- ライブラリ: Chemprop（PyTorch/Lightning）、RDKit、mordredcommunity（記述子、BSD-3）、Polaris（評価の型を流用）
- データ: 顧客の実測 CSV（SMILES＋物性値）、公開データ（PubChem、ChEMBL、ToxCast）を事前検証に
- クラウド: GPU 1枚（L4/A10 クラス）で微調整が回る規模。推論は CPU でも可。秘密保持のため東京リージョン＋顧客 VPC 配布を用意
- その他: 不確かさ推定（アンサンブル／分位点回帰）と適用範囲（applicability domain）の判定は自前で足す必要がある（論文の評価には含まれない）

---

## 7. 規模の分類

**small**。モデルと重みとライブラリがすべて無料・寛容ライセンスで、微調整は GPU 1枚・数十分の規模。工場も専用チップも大規模データ収集も要らず、化学の分かるメンバー1〜2人＋エンジニア1〜2人で、数百万〜数千万円規模で PoC まで到達できる。重いのは顧客の実データでの検証と販売であって、設備ではない。

---

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 「実測が少ない段階で次の分子を絞る」痛みは実在する。MIT News では、ある製薬企業が「物性をモデル化する時はまず CheMeleon から」と全社通知したと Green 教授が述べ、OpenADMET コンテスト上位20件中9件が CheMeleon を使った。ただしこれは**大手製薬**の事例で、狙う国内の中小研究部門に同じ強さの痛みがあることは出典で確認できていない | https://news.mit.edu/2026/how-to-predict-molecule-behavior-with-scant-data-1106 |
| 市場規模と成長 | ○ | material informatics は 2025年1億7,040万ドル→2030年4億1,040万ドル、CAGR 19.2%（MarketsandMarkets）。より広い「AI・データ駆動型材料開発」では2030年に国内6,000億円・世界7兆2,000億円（矢野経済研究所）。国内の母数として医薬品製造業1兆7,683億円・化学工業1兆767億円の研究費（2025年度、総務省） | https://www.prnewswire.co.uk/news-releases/material-informatics-market-worth-410-4-million-in-2030---exclusive-report-by-marketsandmarkets-302389751.html / https://www.yano.co.jp/press-release/show/press_id/4179 / https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf |
| 競合と差別化 | △ | MI-6（100社超・累計約14億円調達）、Matlantis、Schrödinger LiveDesign ML が隣接。ただし MI-6 は配合・実験計画、Matlantis は原子レベル計算が主戦場で、「分子構造から低データの物性・活性を当てる」部分は空いている。CheMeleon を前面に出した商用サービスは今回の検索では見つからず、日本語＋オンプレ＋伴走の組み合わせで入る余地がある。モデルが無料である以上、価値は運用側に置く条件付き | https://thebridge.jp/2023/05/mi-6-series-a-round-funding / https://www.schrodinger.com/platform/products/livedesign-ml/ / https://github.com/JacksonBurns/chemeleon |
| 技術の成熟度（TRL） | ○ | TRL 6〜7相当。査読誌（JCIM、2026-09-14）掲載、58ベンチマークで検証済み、Chemprop 2.2.0 に組み込み済みで重みは自動取得、複数の製薬企業が実務で常用（MIT News）。研究室の試作ではない | https://arxiv.org/abs/2506.15792 / https://news.mit.edu/2026/how-to-predict-molecule-behavior-with-scant-data-1106 |
| 必要な資金と期間 | ○ | モデル・重み・ライブラリが無料、微調整は GPU 1枚規模。数人・数百万〜数千万円で MVP と有償 PoC まで到達できる（上の 7） | https://github.com/JacksonBurns/chemeleon |
| 規制・法務 | △ | 予測そのものは医療機器にも個人情報にも該当しない。ただし化審法の新規化学物質の届出には、分解度・蓄積性・変異原性・一般毒性などの**試験成績**の提出が求められ（届出資料作成マニュアル）、予測値はこれを代替しない。「規制対応に使える」とは売れない。顧客の分子構造は営業秘密なので、秘密保持契約とオンプレ／VPC 実行が条件 | https://www.env.go.jp/chemi/info/shinki/manual.pdf |
| 知財とライセンス | △ | Chemprop は MIT License、CheMeleon リポジトリも MIT License、記述子の mordredcommunity は BSD-3、事前学習データ元の PubChem は NIH の無償公開。論文も「open source, permissively licensed」と明記。ただし **Zenodo 上の学習済み重み（10.5281/zenodo.15426600）のライセンス表示は Zenodo が 429/403 を返して確認できておらず（unverified）**、MIT の特許の有無も未確認。商用開始前の現物確認が条件 | https://raw.githubusercontent.com/chemprop/chemprop/main/LICENSE.txt / https://raw.githubusercontent.com/JacksonBurns/chemeleon/main/LICENSE / https://arxiv.org/abs/2506.15792 |
| 販売チャネル | △ | 研究部門に直接届く既存チャネルを持たないところから始まる。先行の MI-6 は毎週のウェビナーとオフライン施策でリードを取り、データサイエンス出身者がカスタマーサクセスを担うという型を公開しており、模倣可能。学会・業界展示会・受託分析会社との提携が現実的だが、未検証 | https://thebridge.jp/2023/05/mi-6-series-a-round-funding |
| 収益性（単価・継続性） | △ | モデルが無料の OSS なので、ツール単体では価格が付きにくい。PoC（単発・高単価）→ 月額運用（継続）への移行が成立するかが鍵。Matlantis も Schrödinger も価格を公開しておらず個別見積のため、相場を出典で確かめられない | https://monoist.itmedia.co.jp/mn/articles/2107/07/news047.html / https://www.schrodinger.com/platform/products/livedesign-ml/ |
| 主なリスクと打ち手 | △ | ①顧客が自分で無料の Chemprop を回せてしまう → 打ち手: 検証設計・適用範囲・不確かさ・社内説明まで含めて売る。②素材・化粧品の物性では効果が未検証（論文の評価は創薬寄り、上の 1） → 打ち手: 最初の顧客は低分子の活性・ADMET 系に絞り、素材系は有償 PoC で確かめてから広げる。③2位の minimol との差が21勝対20勝と小さい → 打ち手: 顧客データでは CheMeleon・RF・minimol を常に並走させ、勝った方を使う運用にする。④Zenodo の重みライセンス未確認 → 打ち手: 商用前に現物確認、必要なら自前で再事前学習（データは PubChem、手順は論文に記載） | https://arxiv.org/abs/2506.15792 |

**結論: go（scale: small）。** ×は無い。ただし ①商用開始前に学習済み重みのライセンスを現物で確認、②最初の用途は論文の評価と同じ「低分子の活性・ADMET 系の低データ予測」に限定し、素材・化粧品は PoC で確かめてから、という2つの条件付き。
