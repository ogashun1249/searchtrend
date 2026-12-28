# 3次元積層型X線CMOSセンサーによる元素カメラの事業化検討

- 判定: go（条件付き）
- 規模: large
- 理由: センサーは「IMX711」として2026年6月に量産出荷が発表されており、自社で半導体を作らなくても部品として組み込む道がある。点を走査する既存装置は広い範囲の測定に時間がかかり、一括で撮る先行品 SLcam は視野が 12.7mm 角と狭いため、広い視野を室温で一度に撮る元素カメラに条件付きで参入の余地がある。ただし実証は大出力のX線源と金属片によるもので、卓上機や工場での異物検査の性能は示されていないため、go は研究室向けの検出器・装置から始める場合に限る。
- 調査日: 2026-12-28

## 1. 研究の中身

理研とソニーのグループが、X線の光子一つ一つのエネルギーを測り、元素の分布を画像にするセンサーを開発した。IEDM 2026 で2026年12月14日（米国時間）に発表した（https://www.riken.jp/press/2026/20261228_1/index.html）。

- 新しい点: 厚さ650µm のシリコンで生じた電荷を、直径0.2µm の電極に集める画素構造（SCC）。受光チップと読み出しチップの銅電極を直接つなぐ積層と組み合わせた（https://www.riken.jp/press/2026/20261228_1/index.html）。
- 性能: 728×384画素。ノイズ分布のピークは電子20個分。33℃ の暗電流は大半の画素で 400fA 未満。8keV のエネルギー分解能は、分光撮像に最適化した条件で 260eV（https://www.riken.jp/press/2026/20261228_1/index.html）。
- 製品化: ソニーは2026年6月9日に「IMX711」として商品化し、量産出荷を始めると発表した。寸法、画素数、毎秒26,100フレーム、理研の初井氏の画素構造をもとにした点が今回のセンサーと一致する。製品のノイズは標準で電子34個、保証値は60個（https://kyodonewsprwire.jp/release/202606090578）。
- 導入: このセンサーを積んだ検出器 CITIUS は SPring-8、NanoTerasu、APS、ESRF に入っている。X線管を使う研究室や工場の装置は「応用も見込まれます」という段階（https://www.riken.jp/press/2026/20261228_1/index.html）。
- 権利: IEDM の論文本文は確認していない。関連特許の番号と許諾条件も見つからなかった。

### 評価実験の中身

1. **X線管を使った5種類の金属の元素分布撮像（「CITIUS」の文字）**（判定: partial）
   - 問題: Ti・Fe・Ni・Cu・Au の金属片で作った文字にX線を当て、出てくる蛍光X線のエネルギーから、どの場所にどの金属があるかを画像で答える。
   - 比べた条件: 方式や条件を変えた比較はない。1つの試料を1つの構成で撮った実証。2024年の発表資料の同じ題材の実験は、Mo ターゲット 50kV・300mA、毎秒26,100フレーム、326秒、850万フレーム。
   - 原文: 「チタン、鉄、ニッケル、銅、金がそれぞれどの文字に使われているかを画像で識別できることを実証した」（https://www.riken.jp/press/2026/20261228_1/index.html）
   - 用途との違い: 元素の場所を画像で見分ける点は同じだが、試料は金属片の文字で、微小異物・微量元素・実製品、小型X線管では確かめていない。

2. **読み出し回数とエネルギー分解能の測定（5.9keV）**（判定: partial）
   - 問題: 5.9keV のX線を入れ、エネルギーのピークの幅（半値全幅）を測る。
   - 比べた条件: 1画素の信号を1回読む（毎秒26,100フレーム）条件と、8回読む（毎秒2,200フレーム）条件。
   - 原文: 「8-sampling @ 2.2 kframes/s 216 eV FWHM (22 e-rms)」（https://indico.in2p3.fr/event/32425/contributions/142756/attachments/88843/134381/20241118_hatsui_PIXEL2024_pub.pdf）
   - 用途との違い: 元素を見分ける土台の性能だが、検出器単体の測定で、実際の試料の判別精度や検出下限ではない。

読み取る時の注意:

- 実験1は従来のセンサーとの比較ではない。「新しい画素構造だから速く撮れた」とは書けない。
- 実験1の発表資料の 50kV・300mA を掛けると15kW になる（当方の計算。資料は https://indico.in2p3.fr/event/32425/contributions/142756/attachments/88843/134381/20241118_hatsui_PIXEL2024_pub.pdf）。先行品の SLcam は30W のX線管で 1cm² を撮り、像は1分以内に見え始めたが、測定全体は2時間だった（https://arxiv.org/abs/1210.4344）。小型のX線管では、326秒という時間は期待できない。
- 実験2では、1回読みの 360eV が8回読みで 216eV に下がる代わりに、毎秒のフレーム数が約12分の1になった（https://indico.in2p3.fr/event/32425/contributions/142756/attachments/88843/134381/20241118_hatsui_PIXEL2024_pub.pdf）。細かく見分けることと速く撮ることは両立しにくい。
- 毎秒26,100フレームでの8keV の分解能は、2025年の学会要旨では 380eV だった（https://indico.cern.ch/event/1428808/contributions/6505534/attachments/3061332/5413490/abstract_citius.pdf）。260eV と最速の撮影を同時に得られるとは書けない。

## 2. 市場

- 2025年 9.17億ドル、2032年 13.81億ドル（2026〜2032年の年平均成長率 6.0%、QYResearch）。範囲: 世界の蛍光X線分析装置（XRF）。ハンドヘルド型なども含み、元素カメラだけの数字ではない（https://newscast.jp/smart/news/5823302）
- 2025年 37.2億ドル、2026年 40.1億ドル、2032年 64.4億ドル（年平均成長率 8.14%、GII 掲載レポート）。範囲: 世界の蛍光X線市場。上の QYResearch の約4倍で、範囲の取り方が異なるとみられる（https://www.giiresearch.com/report/ires1949953-x-ray-fluorescence-market-by-product-type.html）
- 2025年度の生産高 8,068.7億円（前年度比 107.1%）、輸出高 5,434.0億円。範囲: 日本の分析機器全体。医用検査機器を含み、X線分析装置だけの内訳は表にない（https://www.jaima.or.jp/jp/about/activities/statistics/fy2025/）

研究がそのまま取れる市場（SAM）は、蛍光X線分析装置のうち「数cm の範囲で、主成分の金属元素がどう分布するかを速く見たい」用途に限られる。微量元素、軽元素、数十µm より細かい観察は、最初の対象から外す。この範囲の市場規模は出典が見つからず、数字は書かない。

## 3. 競合と実装例

- **日立ハイテク EA8000E（電池の異物分析装置）**: 透過X線で異物を見つけ、その場所だけをXRFで分析する。200×250mm の範囲の 20µm の金属粒子の検出と組成分析に30分。元素カメラは面の元素を一度に撮るが、20µm の異物を見つける性能は示されていない（https://hha.hitachi-hightech.com/en/product-range/products/benchtop-xrf-analyzers/ea8000-x-ray-particle-contaminant-analyzer）
- **SLcam（IFG、PNSensor などのカラーX線カメラ）**: 走査なしで元素分布を撮る直接の先行品。視野 12.7mm 角、-26℃ で 152eV。IMX711 は 27.88×52.85mm で面積が約9倍、室温動作を狙えるが、分解能は SLcam の方が細かい。現在の販売状況と価格は未確認（https://arxiv.org/abs/1210.4344）
- **Bruker M4 TORNADO などの走査型 micro-XRF**: 20µm 以下の点で 190×160mm をマッピングできる。元素カメラは走査を省ける一方、点の細かさと軽元素では走査型が有利（https://www.mit.pref.miyagi.jp/wp-content/uploads/2022/03/微小部蛍光X線分析装置　（μ-XRF）.pdf）
- **理研ほか mxdCMOS（30素子の集積型SDD）**: 5.9keV で 170eV と分解能が細かく、走査を速くする別の解決策。元素カメラは試料や集光点を動かさない点が違う（https://www.riken.jp/press/2026/20260316_1/index.html）
- **ブルックヘブン国立研究所 3FI**: 同じ目的の一括撮像チップで 8.04keV で 308eV。ただし 32×32 画素の小規模な試作（https://arxiv.org/html/2507.14425）

### 誰が、なぜ既存のものでは足りないのか

- 対象: 既にX線源を持つ材料・電池・電子部品の研究室と、そこへ装置を売る分析機器メーカー。
- 走査型の不足: 点ごとの走査は時間がかかる。韓国の放射光施設の例では、走査型の約6時間に対し、一括撮像は1枚30秒だった。ただし画素数、点の細かさ、検出器が異なり、同じ条件の比較ではない（https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11708863/）。
- 先行カメラの不足: SLcam の視野は 12.7mm 角で、検出器を -26℃ に冷やす（https://arxiv.org/abs/1210.4344）。IMX711 は 27.88×52.85mm（https://kyodonewsprwire.jp/release/202606090578）で、面積は約9倍（当方の計算）。
- 供給の空白: IMX711 を組み込んだ市販の元素カメラは、今回の検索では見つからなかった。存在しないと確かめたわけではない。

電池の 20µm 異物の検査は、日立ハイテクの専用機が既にあり（https://hha.hitachi-hightech.com/en/product-range/products/benchtop-xrf-analyzers/ea8000-x-ray-particle-contaminant-analyzer）、この研究では性能が示されていない。最初の用途にはしない。

## 4. ビジネスモデル

- **許諾を受けて検出器を売る**: DECTRIS は PSI で得た知識を許諾契約で使い、検出器の事業に育てた（https://www.psi.ch/en/news/industry-news/from-researcher-to-entrepreneur）。現在は約150人（https://dectris.com/about-dectris）。
- **用途を絞った装置と保守**: 日立ハイテクは電池の異物という1つの困りごとに合わせた装置を売る（https://hha.hitachi-hightech.com/en/product-range/products/benchtop-xrf-analyzers/ea8000-x-ray-particle-contaminant-analyzer）。
- **後段の処理を作り込む**: 東京エレクトロン デバイスは理研と CITIUS 向けの FPGA 基板を開発し、要件ごとの調整にも対応する（https://monoist.itmedia.co.jp/mn/articles/2604/24/news089.html）。

誰が払うか: 初めは大学・企業の分析部門、次に分析装置メーカー。価格の参考として、税関の蛍光X線分析装置の落札額は 5,333,900円（https://www.customs.go.jp/kyotsu/chotatsu/nyusatsu/n_tokyo/rakusatsu0611.pdf）と 9,350,000円（https://www.customs.go.jp/kyotsu/chotatsu/rakusatsu/r_okinawa/rakusatsu26_003.pdf）だった。元素分布を撮れる機種かは公示からは分からない。

粗利の出方: ハードウェアは部品代が重く、解析ソフト、校正、保守で継続収入を作る形を想定する。センサーの単価が公開されておらず、粗利は計算できない。受託分析だけでは単価を取りにくい。埼玉県の施設は微小部の蛍光X線装置を1時間260円で貸している（https://www.pref.saitama.lg.jp/saitec/kikiriyo/kaihokiki/bunsekikiki/bishobubunseki.html）。

立ち上げの順番: (1) 顧客の実試料での有償検証 → (2) 研究室向けの検出器 → (3) 装置メーカーへの組み込み供給 → (4) 工場向けの専用機。

## 5. 提供の形

1. 研究室向けの元素カメラ（検出器ヘッド＋処理基板＋解析ソフト）。既にX線源を持つ大学・企業の分析部門が、装置に取り付けて使う。
2. X線遮へい箱に入れた卓上の元素撮像装置。電子部品・材料の品質保証の担当者が、不良品の元素の偏りを走査なしで一次確認する（小型X線管での実証が前提）。
3. 分析装置・検査装置メーカー向けの組み込みモジュール。装置メーカーが自社の搬送・X線源と組み合わせる。

## 6. 技術スタック

- センサー: ソニー IMX711（650µm厚シリコン、72.6µm画素、最大毎秒26,100フレーム）
- 読み出し: SLVS-EC 2.88Gbps×48レーンを受けるFPGA基板、500V級のバイアス電源、冷却・温度管理
- X線系: X線管、コリメーターまたはポリキャピラリー、遮へい箱、インターロック
- 処理: 3×3画素の電荷の足し合わせ、画素ごとの校正、スペクトルのピーク分離、元素マップ化（FPGA＋GPU）
- ソフト: Python / C++ の解析、測定レシピ、報告書の出力、既存の品質管理システムとの連携
- データ: 組成が分かる標準試料と、顧客の良品・不良品

センサーの仕様は https://www.sony-semicon.com/files/62/flyer_scientific/IMX711-AABY_Flyer.pdf による。3×3画素の計算を FPGA で行う方法は、理研などが学会要旨で示している。データ量は1モジュールで毎秒 29.19GB になる（https://indico.cern.ch/event/1428808/contributions/6505534/attachments/3061332/5413490/abstract_citius.pdf）。

## 7. 規模の分類

large。センサーは買えても、高速読み出し、高電圧、X線遮へい、校正を備えた装置の開発と保守体制が要るため、数人の会社より分析・検査装置メーカーに向く。解析ソフトだけなら小さく始められるが、装置を持つ相手との提携が前提になる。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 電池では、セル製造で混入する金属異物が安全上の重大な欠陥とされ、日立も異物の種類とサイズの影響を調べる技術を2026年11月に発表した。ただし、元素カメラに費用を払う顧客の声は確認できていない | https://www.mdpi.com/1996-1073/19/11/2511/htm |
| 市場規模と成長 | △ | 蛍光X線分析装置は成長予測だが、調査会社の間で2025年の規模が約4倍違う。一括撮像の元素カメラだけの市場規模は見つからなかった | https://newscast.jp/smart/news/5823302 |
| 競合と差別化 | △ | IMX711 を積んだ市販の元素カメラは今回の検索では見つからず、視野の広さと室温動作で SLcam と差がつく。分解能と微小点では既存の SDD・走査型が有利で、広く速く撮る用途に絞る必要がある | https://arxiv.org/abs/1210.4344 |
| 技術の成熟度（TRLの目安） | △ | センサーは量産出荷が発表され、検出器は放射光施設に導入済み（当方の目安で TRL 8〜9）。X線管を使う研究室・工場向け装置は理研も「見込み」とする段階（同 4〜5） | https://www.riken.jp/press/2026/20261228_1/index.html |
| 必要な資金と期間 | △ | センサー製造の投資は避けられるが、48レーンの高速読み出し、500V の高電圧、X線遮へいを含む装置開発が要る。開発費・期間・センサーの単価を示す出典は見つからず、金額は未確認 | https://www.sony-semicon.com/files/62/flyer_scientific/IMX711-AABY_Flyer.pdf |
| 規制・法務 | △ | 放射線装置室で使う管電圧10kV以上の工業用装置は、2027年10月1日から自動警報装置と安全装置が義務になる。ボックス型などを装置室の外で使う場合は自動警報装置の対象外。輸出管理の該非は未確認 | https://www.mhlw.go.jp/content/001713848.pdf |
| 知財とライセンス | △ | 画素構造は理研の発案で、ソニーと共同開発した。完成品のセンサーを買う形なら画素を自作せずに済むが、関連特許の番号、範囲、利用許諾の条件は確認できなかった | https://kyodonewsprwire.jp/release/202606090578 |
| 販売チャネル | △ | 研究機関・公設試は入札で分析装置を買っており、理化学機器の商社が落札している。工場向けは既存の装置メーカーとの提携が現実的 | https://www.customs.go.jp/kyotsu/chotatsu/nyusatsu/n_tokyo/rakusatsu0611.pdf |
| 収益性（単価・継続性） | △ | 走査機能の有無は不明だが、税関が買った蛍光X線分析装置の落札額は約533万円と935万円。元素カメラの価格と原価は未確認で、保守・ソフト・標準試料の継続収入を組み合わせる必要がある | https://www.customs.go.jp/kyotsu/chotatsu/rakusatsu/r_okinawa/rakusatsu26_003.pdf |
| 主なリスクと打ち手 | △ | 最大のリスクは小型X線管で光子が足りず時間がかかること。装置を作る前に、30〜50W級のX線管と顧客の実試料で、検出下限と時間を既存装置と比べて中止の基準を決める | https://indico.in2p3.fr/event/32425/contributions/142756/attachments/88843/134381/20241118_hatsui_PIXEL2024_pub.pdf |

× はないが、○ もない。次の条件を満たせない時は中止する。

1. 小型X線管と実試料で、既存装置より短い時間で必要な元素を見分けられる。
2. IMX711 の単価、供給条件、特許の扱いをソニーと理研に確認できる。
3. 有償で検証に応じる顧客が見つかる。

電池の異物の種類とサイズの影響は https://monoist.itmedia.co.jp/mn/articles/2611/24/news025.html も参照。

## 確かめられなかったこと

- IEDM 2026 の論文本文と、260eV を測った時のフレーム数
- IMX711 の価格と供給条件、関連特許、輸出管理の該非
- SLcam の現在の販売状況と価格
- 微小異物・微量元素の検出下限、小型X線管での測定時間
- 一括撮像の元素カメラだけの市場規模、開発費と期間

## 出典

- https://www.riken.jp/press/2026/20261228_1/index.html
- https://kyodonewsprwire.jp/release/202606090578
- https://www.sony-semicon.com/files/62/flyer_scientific/IMX711-AABY_Flyer.pdf
- https://indico.in2p3.fr/event/32425/contributions/142756/attachments/88843/134381/20241118_hatsui_PIXEL2024_pub.pdf
- https://indico.cern.ch/event/1428808/contributions/6505534/attachments/3061332/5413490/abstract_citius.pdf
- https://arxiv.org/abs/1210.4344
- https://hha.hitachi-hightech.com/en/product-range/products/benchtop-xrf-analyzers/ea8000-x-ray-particle-contaminant-analyzer
- https://www.riken.jp/press/2026/20260316_1/index.html
- https://monoist.itmedia.co.jp/mn/articles/2604/24/news089.html
- https://arxiv.org/html/2507.14425
- https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11708863/
- https://newscast.jp/smart/news/5823302
- https://www.giiresearch.com/report/ires1949953-x-ray-fluorescence-market-by-product-type.html
- https://www.jaima.or.jp/jp/about/activities/statistics/fy2025/
- https://www.mhlw.go.jp/content/001713848.pdf
- https://www.customs.go.jp/kyotsu/chotatsu/nyusatsu/n_tokyo/rakusatsu0611.pdf
- https://www.customs.go.jp/kyotsu/chotatsu/rakusatsu/r_okinawa/rakusatsu26_003.pdf
- https://www.psi.ch/en/news/industry-news/from-researcher-to-entrepreneur
- https://dectris.com/about-dectris
- https://www.pref.saitama.lg.jp/saitec/kikiriyo/kaihokiki/bunsekikiki/bishobubunseki.html
- https://www.mdpi.com/1996-1073/19/11/2511/htm
- https://monoist.itmedia.co.jp/mn/articles/2611/24/news025.html
- https://www.mit.pref.miyagi.jp/wp-content/uploads/2022/03/微小部蛍光X線分析装置　（μ-XRF）.pdf
