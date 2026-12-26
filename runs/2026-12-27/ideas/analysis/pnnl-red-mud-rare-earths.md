# 赤泥から希土類を段階的に取り出す研究（PNNL）の事業化検討

- 判定: no-go
- 規模: large
- 理由: 新規に参入する事業としては no-go。論文と同じルイジアナの赤泥は ElementUSA が独占的に使えるとされ、論文を出した PNNL 自身が同社の実証計画に参加しているため、第三者が入る余地を出典で示せなかった。同じジャマイカ産の赤泥では、日本軽金属が2013〜14年にパイロットで抽出に成功したものの、市況の悪化で商業化に進まなかった。今回の成果もベンチ規模で、費用と採算の前提は公開情報から確認できず、商業設備は8.5億ドル級の投資になる。
- 調査日: 2026-12-26

## 1. 研究の中身

PNNL などのチームが2026年12月24日に Science で発表した。アルミナを作るバイヤー法の過程で、希土類などが赤泥のどの鉱物に移るかを調べ、その結果に合わせて抽出の順番を設計した（https://api.crossref.org/works/10.1126/science.aeh3926）。

- 新しい点: 炭酸塩を含む鉱物、酸化鉄、ペロブスカイトがそれぞれ別の「貯蔵場所」になり、重希土類はペロブスカイトに残ることを示した（https://api.crossref.org/works/10.1126/science.aeh3926）。
- 結果: 純度96%超の希土類酸化物を3系統得て、赤泥中の希土類の70%超を回収した。スカンジウムは約68%を純度99%の酸化物として回収した（https://www.miragenews.com/bayer-process-prepares-red-mud-for-rare-earth-1800161/）。
- 限界: 要旨は「bench-scale」と明記し、他の原料に使うには「after material-specific validation」が必要だとしている（https://api.crossref.org/works/10.1126/science.aeh3926）。
- 権利: OpenAlex の登録ではオープンアクセスではない（https://api.openalex.org/works/doi:10.1126/science.aeh3926）。PNNL の特許と利用許諾の条件も見つからなかった。

確認の範囲: 論文本文は開けなかった（science.org が403を返した）。読んだのは Crossref に載った論文の要旨と、AAAS の発表文である。

### 評価実験の中身

1. **鉱物の居場所に合わせた段階抽出のベンチ試験**（判定: unverified）
   - 問題: ジャマイカ産ボーキサイト由来の赤泥（ルイジアナの Atalco 精錬所）を入れ、炭酸塩を含む鉱物、酸化鉄、ペロブスカイトを順に狙って抽出し、希土類酸化物・酸化スカンジウムなどの純度と回収率を測る。
   - 比べた条件: 要旨と発表文から分かるのは、3種類の鉱物を順に狙う一続きの工程であることだけ。使った試薬、試料の量、従来の一括浸出などとの比較条件は、本文を開けず未確認。
   - 原文: "we demonstrated a bench-scale extraction sequence that targets these reservoirs"（https://api.crossref.org/works/10.1126/science.aeh3926）
   - 用途との違い: 論文本文を開けず条件を確かめられない。要旨の範囲でも、ベンチ規模の1種類の赤泥での結果で、連続運転や他産地の赤泥での事業とは異なる。
2. **年100万トン処理の技術経済モデル**（判定: unverified）
   - 問題: 年100万トンの赤泥を処理する商業規模の設備を仮定し、得られる重要鉱物の量を見積もる。
   - 比べた条件: 発表文には比較条件、設備費、運転費、価格の前提が書かれておらず未確認。
   - 原文: "potentially offsetting more than 30% of current U.S. rare earth oxide imports"（https://www.miragenews.com/bayer-process-prepares-red-mud-for-rare-earth-1800161/）
   - 用途との違い: 計算上の見積もりで、設備を動かした結果ではない。採算の値も公開情報では確認できない。

どちらも原典の本文で条件を確かめられないため、go の根拠には使わない。「鉱物の居場所に合わせたから回収率が上がった」とも書けない。合わせない場合との比較を確認できていないからである。

「輸入の30%超」の目安（当方の計算）: 米国の2024年の化合物・金属の輸入は約8,600トン、2025年推計は約22,450トンで、基準の年によって大きく変わる（https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf）。年100万トンの処理と70%の回収で30%を満たすには、赤泥の希土類酸化物の濃度が2024年基準で約0.37%、2025年基準で約0.96%必要になる。どの年が基準かは発表文に書かれていない。

## 2. 市場

- 米国の希土類化合物・金属の輸入額 1.65億ドル（2025年推計。2024年は1.68億ドル）。範囲: 米国の輸入。論文のモデルが置き換えを想定する対象に最も近い公的統計（https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf）
- 希土類の世界鉱山生産 39万トン（2025年推計、酸化物換算）。範囲: 世界全体、全元素（https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf）
- 酸化スカンジウムの世界消費 60トン、生産 約80トン、生産能力 90トン超（2025年推計）。価格は1kgあたり640ドル（純度99.99%）。範囲: 世界全体、酸化スカンジウム（https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-scandium.pdf）
- 2030年に73.863億ドル、2024年は51.391億ドル、年平均成長率6.2%。範囲: 世界の希土類金属市場（MarketsandMarkets）（https://marketsandmarkets.com/PressReleases/rare-earth-metals.asp）
- 2030年に62.8億ドル、2025〜2030年の年平均成長率8.6%。範囲: 世界の希土類元素市場（Grand View Research）（https://www.grandviewresearch.com/press-release/global-rare-earth-elements-market）
- 2026年 208.02キロトンから2031年 273.30キロトン、年平均成長率5.61%。範囲: 世界の希土類元素市場、金額ではなく数量（Mordor Intelligence）（https://www.mordorintelligence.com/industry-reports/rare-earth-elements-market）
- ガリウム需要は2025年 約1,000トンから2030年 1,738トン。範囲: 世界全体（S&P Global Energy の推計を報じた記事）（https://greekcitytimes.com/2026/08/18/new-battlefield-for-gallium/）

調査会社の数字は、金額か数量か、どの元素や加工段階まで含むかが違い、そのまま比べられない。

取れる市場（SAM）は「希土類市場全体」ではない。希土類の濃度が高い赤泥を持ち、残渣の処分に困り、中国以外からの調達に上乗せ価格を払う買い手がいる地域に限られる。米国ではアルミナを作る精錬所が事実上 Atalco だけで（https://www.miragenews.com/bayer-process-prepares-red-mud-for-rare-earth-1800161/）、その赤泥は ElementUSA が押さえているとされる（https://www.metaltechnews.com/story/2026/06/10/mining-tech/elementusa-adds-rare-earths-to-louisiana/2789.html）。

日本では、赤泥の海洋投入処分が2015年3月末で終わった（https://www.env.go.jp/press/101678.html）。国内で新しく出る赤泥を原料にする案は成り立ちにくいとみられるが、現在の国内の発生量は確認できていない。重要鉱物の供給網への公的支援は広がっている（https://newswitch.jp/p/47654）。ただし対象は主に海外の鉱山や製錬で、この方法が対象になるかは分からない。

## 3. 競合と実装例

- **ElementUSA**: 同じ州の同じ赤泥、約3,400万トンを独占的に使えるとされる。湿式と乾式を組み合わせて銑鉄も作る。PNNL の方法は鉱物ごとに順に取り出す点が違うが、PNNL は同社の実証計画の参加機関でもある（https://www.metaltechnews.com/story/2026/06/10/mining-tech/elementusa-adds-rare-earths-to-louisiana/2789.html）
- **FAST Metals**: 先に鉄を除くモジュール式の湿式製錬。430万ドルを調達し、週1トンの試験の顧客を得た。PNNL の方法は炭酸塩鉱物から始めて重希土類の居場所まで狙う点が違うが、優劣を比べた公開データは確認できない（https://www.metaltechnews.com/story/2026/08/05/mining-tech/fast-metals-extracts-value-from-red-mud/2863.html）
- **ATALCO（Atlantic Alumina）**: 赤泥の発生元。2026年に計8億ドルを確保し、自社でガリウムのパイロット設備を建てた。原料を持つ側が自ら回収に動いている（https://www.kitco.com/news/off-the-wire/2026-08-31/us-alumina-producer-atalco-raises-another-350-million-gramercy）
- **Metlen（ギリシャ）**: アルミナ精錬に併設して年50トンのガリウムを作る計画。希土類を赤泥から取る PNNL の方法とは対象が違うが、欧州の精錬所への併設で先行する（https://greekcitytimes.com/2026/08/18/new-battlefield-for-gallium/）
- **日本軽金属とジャマイカ・ボーキサイト研究所**: 同じジャマイカ産の赤泥からの抽出をパイロットで実施し、特許2件を等分で持つ契約を結んだ。PNNL の新しさは、鉱物ごとの分布を調べて工程を設計した点にある（https://jis.gov.jm/jamaica-full-ownership-rare-earth-element-plant/）

補足:
- ElementUSA は、商業規模での継続生産をまだ実証していない（https://rareearthexchanges.com/news/elementusa-ambitious-critical-minerals-developer-will-the-group-execute-commercially-at-scale/）。空いているように見えるが、これは同社が解くべき課題で、第三者に開かれた余地ではない。
- 米エネルギー省が選んだ実証計画は、コロラド鉱山大学を代表に、ElementUSA と PNNL が参加機関に入っている（https://www.energy.gov/node/4858594）。選定は交渉の開始で、資金提供の確約ではない。
- 日本軽金属の計画は500万ドル規模で（https://www.jamaicaobserver.com/2013/10/23/a-rare-find/）、2014年に市況を理由に商業化の協議を止め、設備をジャマイカ側に引き渡した（https://jis.gov.jm/jamaica-full-ownership-rare-earth-element-plant/）。
- ジャマイカ政府は2026年5月、現地の事業者とパイロット設備を商業設備に広げる協議が進んでいると説明した（https://jis.gov.jm/renewed-drive-to-benefit-from-red-mud/）。ここにも先行者がいる。

参入の余地の検討: 米国以外の精錬所、分析の受託、ライセンスの3方向を考えた。どれも「誰が、なぜ既存のものでは足りないのか」を出典で示せなかった。

## 4. ビジネスモデル

- **原料の独占利用権と、複数の金属の販売（公的資金で実証）**: ElementUSA（https://www.opportunitylouisiana.gov/news/louisiana-secures-elementusas-850-million-investment-decision-advancing-u-s-critical-minerals-supply-chain）
- **廃棄物の持ち主から処理を引き受け、取り出した金属も売る**: FAST Metals と Metalox の週1トンの試験（https://www.metaltechnews.com/story/2026/08/05/mining-tech/fast-metals-extracts-value-from-red-mud/2863.html）
- **精錬所への併設と長期の引き取り契約**: Metlen（将来の生産量の約25%について契約）（https://greekcitytimes.com/2026/08/18/new-battlefield-for-gallium/）

払うのは、金属を買う合金・磁石・半導体材料の会社と、残渣を減らしたい精錬会社の2者になる。FAST Metals の CEO は「鉄で運転費をまかない、残りが利益」と話すが、同社の主張で、実績ではない（https://techcrunch.com/2026/07/29/fast-metals-is-treating-waste-with-more-waste-to-extract-critical-minerals/）。PNNL の方法の粗利は、試薬と残渣処理の費用が分からず見積もれない。

始めるなら、赤泥の分析、対象の赤泥でのベンチ試験、週1トン級の試験、引き取り契約、実証設備の順になる。

## 5. 提供の形

1. アルミナ精錬所に併設する専用プラント（精錬会社や重要鉱物の開発会社が運営し、合金・磁石・半導体材料の会社に売る）
2. 精錬所や残渣の管理会社に向けた、赤泥の鉱物分析と抽出試験の受託（投資を決める前に、自社の赤泥に合う工程を調べる場面）
3. 既存の回収会社への工程ライセンス（特許の有無が未確認のため、現時点では仮の案）

2案目は小さく始められるが、需要を示す出典を見つけられなかった。

## 6. 技術スタック

- 鉱物分析: 放射光の高分解能X線回折、SEM-EDS、STEM
- 湿式製錬: 段階的な浸出、固液分離、溶媒抽出またはイオン交換、沈殿、焼成（論文で使った試薬と装置は未確認）
- 副産物の処理: 鉄粉・二酸化チタン・ガリウムの分離
- 残渣と廃液の処理: 中和、放射性核種と重金属の監視
- 設計: プロセスシミュレーションと技術経済モデル、ICP-MS による品質管理

## 7. 規模の分類

`large`。近い事業の ElementUSA は8.5億ドルの投資を計画し、国防総省の2,990万ドルの支援で実証設備から始める（https://www.opportunitylouisiana.gov/news/louisiana-secures-elementusas-850-million-investment-decision-advancing-u-s-critical-minerals-supply-chain）。放射性核種を含む強アルカリの残渣を大量に扱うため、許認可と設備の負担も大きい。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 米国は2025年に希土類の化合物・金属の見かけ消費の67%を純輸入に頼り、中国は2025年4月に一部元素の輸出管理を強めた。赤泥も世界で増え続けている。 | https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf |
| 市場規模と成長 | △ | ガリウムの需要は伸びる見込みだが、酸化スカンジウムの世界消費は60トンしかない。640ドル/kg を掛けると約3,800万ドル（当方の計算）で、供給が増えると値崩れしやすい。 | https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-scandium.pdf |
| 競合と差別化 | × | 既存企業があるからではなく、参入の余地を具体的に言えないため。論文と同じ原料は ElementUSA が独占的に使えるとされ、PNNL は同社の実証計画の参加機関。他の産地は論文が「材料ごとの検証の後」としており、使える根拠がまだない。 | https://www.energy.gov/node/4858594 |
| 技術の成熟度 | △ | 要旨にベンチ規模と明記。TRL は3〜4程度（当方の推定）。連続運転と試薬の再利用の実績は確認できない。 | https://api.crossref.org/works/10.1126/science.aeh3926 |
| 必要な資金と期間 | × | ElementUSA の計画は8.5億ドル。実証設備の着工が2027年半ば、初生産が2028年第3四半期の目標で、2021年の計画発表から7年かかる。 | https://www.opportunitylouisiana.gov/news/louisiana-secures-elementusas-850-million-investment-decision-advancing-u-s-critical-minerals-supply-chain |
| 規制・法務 | △ | 赤泥にはウラン・トリウム・ラジウムが含まれ、アルカリ性も強い。EPA のページは、米国では赤泥の二次利用を現在承認していないと書く。許認可の確認が前提になる。 | https://www.epa.gov/node/81463 |
| 知財とライセンス | △ | PNNL の特許や利用条件は確認できなかった。日本軽金属とジャマイカ側の特許2件など先行権利もある。ジャマイカ政府は、国外にある同国産の赤泥にも採掘ロイヤルティが及ぶとの見解を示し、法務長官に照会している。 | https://jis.gov.jm/renewed-drive-to-benefit-from-red-mud/ |
| 販売チャネル | △ | 米国防兵站局が酸化スカンジウムの備蓄調達を発表するなど公的な買い手はいるが、対象はカナダの供給元。買い手ごとの純度の基準を満たす必要もある。 | https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-scandium.pdf |
| 収益性 | × | 論文の採算の前提を確認できない。同じジャマイカ産の赤泥では、パイロットで抽出できた後、市況の変化で採算が合わないとされ止まった前例がある。 | https://past.jamaica-gleaner.com/article/news/20150422/rare-earth-not-dead-says-paulwell |
| 主なリスクと打ち手 | △ | 価格の下落、原料の権利、残渣の処理が主なリスク。複数の金属の販売、最低価格つきの引き取り契約、原料の持ち主との共同事業で和らげられるが、新規の会社が単独でそろえるのは難しい。 | https://jis.gov.jm/jamaica-full-ownership-rare-earth-element-plant/ |

2021年のレビューは、赤泥からスカンジウムだけを取り出しても経済面と環境面のリスクに見合わず、TRL 4 を超える研究が明らかに足りないと結論づけた（https://hal.univ-lorraine.fr/hal-03465544/document）。2026年11月のプレプリントも、試薬、水、精製での損失、残渣の管理のデータが足りないと指摘している（https://www.preprints.org/manuscript/202611.2362）。

### 判定を見直す条件

- 論文本文か補足資料で、費用、試薬の量、価格の前提が確認でき、価格が下がっても採算が合うと示された時。
- ジャマイカ産以外の赤泥で、同じ程度の回収率が示された時。
- PNNL の特許が非独占で許諾され、原料の持ち主と組める見込みが出た時。
- ElementUSA の実証設備（2028年第3四半期に初生産の目標）の結果が公表された時。

## 使った出典

- https://doi.org/10.1126/science.aeh3926
- https://api.crossref.org/works/10.1126/science.aeh3926
- https://www.eurekalert.org/news-releases/1156740
- https://www.miragenews.com/bayer-process-prepares-red-mud-for-rare-earth-1800161/
- https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-rare-earths.pdf
- https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-scandium.pdf
- https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-gallium.pdf
- https://www.opportunitylouisiana.gov/news/louisiana-secures-elementusas-850-million-investment-decision-advancing-u-s-critical-minerals-supply-chain
- https://www.energy.gov/node/4858594
- https://www.metaltechnews.com/story/2026/06/10/mining-tech/elementusa-adds-rare-earths-to-louisiana/2789.html
- https://www.metaltechnews.com/story/2026/08/05/mining-tech/fast-metals-extracts-value-from-red-mud/2863.html
- https://techcrunch.com/2026/07/29/fast-metals-is-treating-waste-with-more-waste-to-extract-critical-minerals/
- https://rareearthexchanges.com/news/elementusa-ambitious-critical-minerals-developer-will-the-group-execute-commercially-at-scale/
- https://www.kitco.com/news/off-the-wire/2026-08-31/us-alumina-producer-atalco-raises-another-350-million-gramercy
- https://greekcitytimes.com/2026/08/18/new-battlefield-for-gallium/
- https://www.grandviewresearch.com/press-release/global-rare-earth-elements-market
- https://marketsandmarkets.com/PressReleases/rare-earth-metals.asp
- https://www.mordorintelligence.com/industry-reports/rare-earth-elements-market
- https://jis.gov.jm/jamaica-full-ownership-rare-earth-element-plant/
- https://jis.gov.jm/renewed-drive-to-benefit-from-red-mud/
- https://past.jamaica-gleaner.com/article/news/20150422/rare-earth-not-dead-says-paulwell
- https://www.jamaicaobserver.com/2013/10/23/a-rare-find/
- https://www.epa.gov/node/81463
- https://hal.univ-lorraine.fr/hal-03465544/document
- https://www.preprints.org/manuscript/202611.2362
- https://www.env.go.jp/press/101678.html
- https://www.wpi.edu/offices/intellectual-property-innovation/catalog/cheap-novel-process-obtain-scandium-red-mud-high-selectivity
- https://newswitch.jp/p/47654
- https://alustory.international-aluminium.org/?p=376
