# スマートELISA（産総研・ニッポー）の事業性の検討

- 判定: **no-go**
- 規模: small
- 理由: 小麦を食品抽出液で測れることは特許の実施例で確かめたが、公定法との相関0.99の原典は開けず、中心の根拠にできなかった。15分の簡易キット、反応1時間50分の定量キット、最短2営業日の受託が既にあり、それでは足りない顧客を出典で示せない。関連特許の一部を、検査キットで国内首位と報じられた（2018年）日本ハムが共有しており、許諾条件とチップの価格も公開されていないため no-go とする。

## 1. 研究の中身

- 検体と試薬を小さなチップに滴下し、発色をスマートフォンか専用の小型装置で読み取り、複数の項目を定量する。2026-12-08 に、ニッポーが企業向けの部材供給と評価用チップの出荷を始めると発表した（https://www.aist.go.jp/aist_j/press_release/pr2026/pr20261208/pr20261208.html）。
- 新しいのは供給体制である。流路チップの原理は、2018年までの成果を載せた科研費の報告に既にある（https://kaken.nii.ac.jp/file/KAKENHI-PROJECT-16K05833/16K05833seika.pdf）。
- 発表の数値は、新型コロナ抗体3種を15分、食物アレルゲンを「従来2日程度」から90分、公定法との相関係数0.99、10社以上との連携（https://www.aist.go.jp/aist_j/press_release/pr2026/pr20261208/pr20261208.html）。
- 発表には特許が16件並ぶ。うち3件（第7573247号、第7835404号、第7620940号）は産総研と日本ハムの共有（https://www.aist.go.jp/aist_j/press_release/pr2026/pr20261208/pr20261208.html）。
- 読み取りアプリは App Store で59.99ドル（2026年12月時点の米国ストア、https://apps.apple.com/us/app/smartelisa/id6759138576）。
- チップの価格と許諾の条件は、公開情報では見つからなかった。産総研四国のセミナー案内は「OEM展開が容易」としている（https://www.aist.go.jp/Portals/0/shikoku/images/shikoku_news/pdf/2025/258.pdf）。

### 評価実験の中身

**小麦を加えた食品の測定（用途との一致: partial）**
小麦粉末を加えて作った食品の抽出液をチップに滴下し、発色の吸光度から小麦が測れるかを答える実験。渡した試料を3つで変えた。小麦標準液（25ng/mL）、鶏肉団子の抽出液、スイートポテトの抽出液（食品はいずれも小麦タンパク質10μg/gになるよう調製し、20倍量の液で抽出後さらに20倍希釈）。公定法のELISAとの比較はこの実施例には無い。原文は「スイートポテトと鶏肉団子から抽出された測定試料を用いて、小麦の測定を行うことができた」（https://patents.google.com/patent/JP7573247B2/ja）。用途との違いは、小麦1項目・食品2種類の動作確認で、工場の担当者が多様な製品やふき取り液を測る用途での正確さ、公定法との一致、抽出を含む総時間は示していない。

**公定法との相関0.99（unverified）**
発表の原文は「公定法のマイクロプレートELISAとの高い相関（相関係数0.99）を確認しており」（https://www.aist.go.jp/aist_j/press_release/pr2026/pr20261208/pr20261208.html）。未確認。アレルゲンの種類、食品の種類、試料数、濃度範囲、抽出条件が発表資料に書かれていない。原典を読めていないので、go の根拠に使わない。

**CRP・インフルエンザ抗原の測定（different）**
CRPの化学発光ELISAで、反応の場をフィルム製マイクロ流路とセルロース膜で変えて比べた。インフルエンザは市販の発色ELISAキットを流路で使い、96ウェルプレートと感度を比べた。原文は「96wellマイクロプレートと同程度の感度で検知した」（https://kaken.nii.ac.jp/file/KAKENHI-PROJECT-16K05833/16K05833seika.pdf）。食品ではなくモデル抗原の測定なので、食品検査の根拠には使わない。

## 2. 市場

- 世界の食品アレルゲン検査市場（Mordor Intelligence）。日本だけの数字ではない: 2025年11.8億ドル、2026年13.5億ドル、2031年18.9億ドル（2026〜2031年 CAGR 6.96%）（https://www.mordorintelligence.com/ja/industry-reports/food-allergen-testing-market）
- 世界の食品アレルゲン検査市場（360iResearch）: 2025年9.73億ドル、2026年10.55億ドル、2032年18.28億ドル（CAGR 9.43%）（https://www.gii.co.jp/report/ires1607053-food-allergen-testing-market-by-technology-enzyme.html）
- 世界の食品アレルゲン検査市場（The Business Research Company）: 2029年15.9億ドル（CAGR 9.5%）（https://www.gii.co.jp/report/tbrc1509638-food-allergen-testing-global-market-report.html）
- 日本の食料品製造業の事業所の割合。アレルゲン検査をする事業所の数ではない: 製造業222,200事業所のうち食料品製造業は11.1%（2024年6月1日時点）（https://www.meti.go.jp/statistics/tyo/kkj/pdf/seizo_youyaku2024.pdf）
- 日本の自主回収の届出件数（市場規模ではなく課題の大きさの参考）: 食品表示法に基づく自主回収の届出1,745件、理由の56%がアレルゲン（令和7年度）（https://www.caa.go.jp/policies/policy/food_labeling/meeting_materials/assets/food_labeling_cms203_261130_03.pdf）

調査会社の数字は2025年で約9.7億〜11.8億ドルと幅がある。日本だけの規模を示す公開の数字は確認できなかった。

取れる市場（SAM）は、日本の食品工場のうち、ELISAの読み取り装置を持たず、出荷前や洗浄後に当日の数値が要るところに絞られる。その数を示す統計は見つからなかった。

課題の大きさには注意が要る。自主回収の理由の56%はアレルゲンだが、回収全体の発生原因は「ラベルの誤入力・入力漏れ」41%と「貼り間違い」39%で、約8割を占める（https://www.caa.go.jp/policies/policy/food_labeling/meeting_materials/assets/food_labeling_cms203_261130_03.pdf）。検査キットでは防げない原因が中心である。

## 3. 競合と実装例

- 日本ハム FASTKITエライザ Ver.III: 定量、96回用79,800円。反応は60+60+30+20分、抽出は室温12時間以上。スマートELISAは発表上は90分で終わるが、原典で条件を確かめられていない（https://labchem-wako.fujifilm.com/jp/catalog/pdf/catalog_0006.pdf）
- 日本ハム FASTKITスリム: 滴下後15分、20回用32,500円の定性検査。スマートELISAは数値を出せる点が違うが、工場がその差に払う意思は確認できない（https://labchem-wako.fujifilm.com/jp/catalog/pdf/catalog_0006.pdf）
- 森永生科学研究所 モリナガFASPEKエライザII: 反応1時間50分で0.31ppmから定量。抽出液が簡易キットと共通で、陽性の検体をそのまま数値化できる。スマートELISAの違いは読み取り装置が要らないこと（https://mono.ipros.com/product/detail/2000606814）
- R-Biopharm RIDA QUICK Gluten quant.＋RIDA SMART APP: 反応10分、スマートフォンで定量する試験紙が既に市販。対象はグルテンで、日本の特定原材料9品目すべてではない。スマートELISAは試薬を替えて品目を増やせるとされる（https://food.r-biopharm.com/products/ridaquick-gluten-quant/）
- ビジョンバイオ（受託検査）: ELISA法11,000円〜（8〜10営業日）、18,000円〜（3〜4営業日）、36,000円〜（2営業日）。通知法に準じた結果を出せる。スマートELISAは当日に結果が出るが、公的な検査方法として認められたことは確認できない（https://mono.ipros.com/product/detail/2000850214）

日本ハムは、検査キットで国内シェア1位と報じられている（https://newswitch.jp/p/13228、2018年6月の記事）。2026年4月にもカシューナッツ用のキットを2種類出した（https://news.nissyoku.co.jp/news/hirose20260414020610659）。

既存のもので足りない点の候補は「装置なしで、日本の特定原材料を、当日に定量する」こと。群馬県の公設試験場も、試薬代が約8万円で期限が1年と短く、1キット1品目であることを、検査の受託を始めにくい理由に挙げた（https://www.tec-lab.pref.gunma.jp/wp-content/uploads/2023/01/H31_08.pdf、2019年）。ただし、これは試験場の事情で、食品工場がチップに払う根拠にはならない。既存のものがあるから × なのではなく、足りない顧客を具体的に示せないため × とした。

## 4. ビジネスモデル

- 装置は軽く、チップ・試薬の消耗品で稼ぐ: 日本ハム FASTKIT（96回用79,800円、簡易キット20回用32,500円）（https://labchem-wako.fujifilm.com/jp/catalog/pdf/catalog_0006.pdf）
- 試験紙＋読み取りアプリ: R-Biopharm RIDA SMART APP Allergen（https://food.r-biopharm.com/products/rida-smart-app-allergen/）
- 受託検査（短納期ほど高い料金）: ビジョンバイオ（https://mono.ipros.com/product/detail/2000850214）

払うのは食品工場の品質管理部門で、検査1回ごとの消耗品費になる。比べられる相手は、簡易キットの1回約1,600円（32,500円÷20回）と、受託の1検体11,000円以上である（https://labchem-wako.fujifilm.com/jp/catalog/pdf/catalog_0006.pdf 、https://mono.ipros.com/product/detail/2000850214）。粗利はチップの仕入れ値と許諾料で決まるが、どちらも不明。

進めるなら、(1) 許諾と価格の確認、(2) 1品目で公定法との併行試験、(3) 数工場で有料の試行、(4) 品目の追加、の順になる。

## 5. 提供の形

- 食品工場の品質管理担当者向けの、抗体を固定済みの検査キット＋スマートフォンの記録アプリ
- 受託検査会社や食品コンサルタントが訪問して当日に測るサービス
- 既存のELISA試薬メーカーに、チップへの載せ替えと評価を請け負う受託開発

## 6. 技術スタック

- ニッポーの評価用チップ・部材（産総研の特許が基盤）
- 特定原材料の抗体ペア、HRP標識抗体、発色剤TMB、標準品
- 食品からの抽出液と前処理器具（粉砕、ろ過または遠心）
- iPhoneのカメラによる吸光度測定（SmartELISAアプリ）と4係数ロジスティック検量線
- 検査記録のクラウド保存、公定法ELISAとの比較試験

## 7. 規模の分類

small。部材と評価用チップを買えるので、数人で評価を始められる（https://www.aist.go.jp/aist_j/press_release/pr2026/pr20261208/pr20261208.html）。チップの製造まで自社で持つなら large になる。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 自主回収の理由の56%はアレルゲンだが、回収全体の発生原因は表示の誤入力・入力漏れ41%と貼り間違い39%で約8割を占め、検査では防げないものが多い。工場が当日の定量に払う意思を示す調査は見つからなかった | https://www.caa.go.jp/policies/policy/food_labeling/meeting_materials/assets/food_labeling_cms203_261130_03.pdf |
| 市場規模と成長 | △ | 世界の市場は2025年に約9.7〜11.8億ドルで年7〜9%台の成長予測だが、日本の自主検査向けの規模は確認できない | https://www.mordorintelligence.com/ja/industry-reports/food-allergen-testing-market |
| 競合と差別化 | × | 定性は15分の簡易キット、定量は反応1時間50分のキットと2営業日の受託、スマートフォンで定量する試験紙（グルテン）が既にある。これらで足りない顧客が誰で、どれだけいるかを出典で言えない | https://mono.ipros.com/product/detail/2000606814 |
| 技術の成熟度 | △ | 評価用チップの出荷段階で、TRLは6前後と推定。公定法との相関0.99の原典、保存期間、ロット差は未確認 | https://www.aist.go.jp/aist_j/press_release/pr2026/pr20261208/pr20261208.html |
| 必要な資金と期間 | △ | 数人で評価は始められるが、抗体の調達、品目ごとの評価、許諾の費用が不明。チップの価格は公開情報で見つからない | https://www.aist.go.jp/aist_j/press_release/pr2026/pr20261208/pr20261208.html |
| 規制・法務 | △ | 自社の工程管理に使う検査で、公的な検査方法と名乗るには通知の基準（試験室間の評価、または改良法として傾き0.75〜1.25・相関0.9以上など）を満たす必要がある。人の検体に広げると医療機器・体外診断用医薬品の規制の確認が別に要る | https://www.caa.go.jp/policies/policy/food_labeling/food_labeling_act/assets/food_labeling_cms201_261001_07.pdf |
| 知財とライセンス | △ | 3件の特許が産総研と日本ハムの共有。共有特許の実施許諾には他の共有者の同意が要る（特許法73条3項）。日本ハムは検査キットで国内首位と報じられた（2018年）販売元でもある。これらの特許が供給チップに及ぶか、許諾条件は未確認 | https://laws.e-gov.go.jp/law/334AC0000000121 |
| 販売チャネル | △ | 食品工場には試薬商社や受託検査会社の経路があるが、既存のキットメーカーが先に押さえている | https://labchem-wako.fujifilm.com/jp/catalog/pdf/catalog_0006.pdf |
| 収益性 | △ | 競合の実売の目安は簡易キットで1回約1,600円（32,500円÷20）。チップの仕入れ値が分からず、粗利を計算できない | https://labchem-wako.fujifilm.com/jp/catalog/pdf/catalog_0006.pdf |
| 主なリスクと打ち手 | △ | 誤った陰性による健康被害、供給元が1社、許諾が得られないこと。打ち手は公定法との併行試験、用途を工程管理に限ること、契約前の許諾確認 | https://www.caa.go.jp/policies/policy/food_labeling/food_labeling_act/assets/food_labeling_cms201_261001_07.pdf |

公的な検査方法の改良法として認められるには、従来法との比較で10種以上の試料を使い、傾き0.75〜1.25、相関係数0.9以上などを示す必要がある（https://www.caa.go.jp/policies/policy/food_labeling/food_labeling_act/assets/food_labeling_cms201_261001_07.pdf）。相関0.99という数字だけでは、この条件を満たしたかは分からない。

## 再検討の条件

- 相関0.99の原典で、品目、食品の種類、試料数、傾きを確かめられること
- 産総研・日本ハム・ニッポーから、第三者がアレルゲン用途で使える許諾とチップの価格を得られること
- 当日の定量に費用を払う食品工場を、聞き取りで複数確かめられること

## 出典

- https://www.aist.go.jp/aist_j/press_release/pr2026/pr20261208/pr20261208.html
- https://patents.google.com/patent/JP7573247B2/ja
- https://patents.google.com/patent/JP7835404B2/ja
- https://patents.google.com/patent/JP7620940B2/ja
- https://kaken.nii.ac.jp/file/KAKENHI-PROJECT-16K05833/16K05833seika.pdf
- https://www.caa.go.jp/policies/policy/food_labeling/food_labeling_act/assets/food_labeling_cms201_261001_07.pdf
- https://www.caa.go.jp/policies/policy/food_labeling/meeting_materials/assets/food_labeling_cms203_261130_03.pdf
- https://www.meti.go.jp/statistics/tyo/kkj/pdf/seizo_youyaku2024.pdf
- https://www.mordorintelligence.com/ja/industry-reports/food-allergen-testing-market
- https://www.gii.co.jp/report/ires1607053-food-allergen-testing-market-by-technology-enzyme.html
- https://www.gii.co.jp/report/tbrc1509638-food-allergen-testing-global-market-report.html
- https://labchem-wako.fujifilm.com/jp/catalog/pdf/catalog_0006.pdf
- https://mono.ipros.com/product/detail/2000606814
- https://mono.ipros.com/product/detail/2000850214
- https://food.r-biopharm.com/products/ridaquick-gluten-quant/
- https://food.r-biopharm.com/products/rida-smart-app-allergen/
- https://newswitch.jp/p/13228
- https://apps.apple.com/us/app/smartelisa/id6759138576
- https://www.aist.go.jp/Portals/0/shikoku/images/shikoku_news/pdf/2025/258.pdf
- https://laws.e-gov.go.jp/law/334AC0000000121
- https://www.tec-lab.pref.gunma.jp/wp-content/uploads/2023/01/H31_08.pdf
- https://news.nissyoku.co.jp/news/hirose20260414020610659
