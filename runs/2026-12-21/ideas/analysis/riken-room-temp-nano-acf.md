# 常温・無加圧で接合できるナノ厚さ伸縮 ACF（理研ほか）の事業性の検討

- id: riken-room-temp-nano-acf
- 判定: **no-go**（規模の分類: small）
- 調査日: 2026-12-20

## 1. 研究の中身

- 一次情報: 理研プレスリリース（2026-09-19） https://www.riken.jp/press/2026/20260919_1/index.html
  - 論文: Katayama, Sun, Shigehara, Inoue, Hashizume, Umezu, Fukuda, Lee, Someya, "Gas-permeable and stretchable nanoscale anisotropic conductive film for room-temperature, pressure-free interconnections", *Science Advances*（2026-09-18 オンライン）, DOI 10.1126/sciadv.aeh6203（同上）
  - 報道: EE Times Japan（2026-09-28） https://eetimes.itmedia.co.jp/ee/articles/2609/28/news040.html
- 何が新しいか: 従来の ACF は厚さが数 µm 以上のものが多く、接合に熱・圧力・紫外線が要るため、生体組織や超薄型デバイスを傷めるおそれがあった。今回のフィルムは、円盤状に並べた銀ナノワイヤをスプレー塗布し、SEBS エラストマーを含浸させて作る。エタノールが揮発する力を使い、**大気中・常温・無加圧**で接合できる（理研プレス）。
- 数値で示された有用性（いずれも理研プレス）:
  - 膜厚 約 300 nm
  - 引張ひずみ 500% 超でも厚み方向の導通を保ち、破損しない。1,000 回の繰り返し伸縮後も厚み方向抵抗の変化はわずか
  - 200 µm 間隔の電極間で面内の絶縁を保つ。実証の配線ピッチは 500 µm
  - 水蒸気透過率 1,200 g/m²/day（一般的な皮膚貼付用医療フィルムを上回る）
  - 曲率半径 500 µm の波状曲面や、皮膚の凹凸に密着する。手首の皮膚上で発光素子が動くことを確認
- 示されていないこと: 接続抵抗の絶対値、伸長時の抵抗変化の数値、高温高湿・汗・長期保存での信頼性、量産プロセス（理研プレス・EE Times のどちらにも記載なし）。今後の課題として、配線の高密度化・微細化と、生体親和性・耐環境性の向上が挙げられている（理研プレス）。
- 先行研究: 同じグループは 2021 年に、水蒸気プラズマで金電極を常温・無加圧で直接接合する方法を発表している（接合抵抗 0.07 Ω、曲げ半径 2.5 mm で 1 万回曲げても変化 1% 未満） https://www.waseda.jp/top/news/77530
- ライセンス・特許: プレスにも報道にも特許出願や企業連携の記載はない（確認できなかった）。理研の成果を使うスタートアップへのライセンスは原則として通常実施権で、必要と認められれば独占的な許諾もある。対価を新株予約権で払う選択肢もあり、窓口は理研イノベーション https://www.riken.jp/collab/startup/index.html
- 周辺の知財: 韓国 POSTECH が「Stretchable ACF」の米国特許を取得している。US12424347B2、優先日 2020-12-10、登録 2025-09-23。高分子フィルムに導電粒子を整列させ、上下の面に露出させる構成 https://patents.google.com/patent/US12424347B2/en 。今回の「表面に一部を露出させた銀ナノワイヤ＋エラストマー」と構成が近く、自由実施（FTO）の確認が必要。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 18 億ドル（2022）→ 33 億ドル（2032）、CAGR 6.5% | ACF 全体（主用途はディスプレイ。ディスプレイ向けは 2022 年で 7.36 億ドル） | GMI https://www.gminsights.com/industry-analysis/anisotropic-conductive-film-market |
| デクセリアルズの ACF 世界シェア 74% | ディスプレイ関連の ACF（富士キメラ総研「2025 ディスプレイ関連市場の現状と将来展望」） | 電波新聞 2025-09-08 https://dempa-digital.com/article/690139 |
| 50 億ドル（2025）→ 279 億ドル（2035）、CAGR 18.4%（2026〜2035）。うち医療用ウェアラブル 19 億ドル（2025） | ストレッチャブルエレクトロニクス全体（電池・回路・センサー等を含む） | GMI https://www.gminsights.com/industry-analysis/stretchable-electronics-market |
| 4.12 億ドル（2023 見込み、2015 年時点の予測） | ストレッチャブルエレクトロニクス（古い予測で、CAGR 121.3% は参考程度） | MarketsandMarkets https://www.marketsandmarkets.com/PressReleases/stretchable-electronic.asp |
| 99.5 億ドル（2024）→ 157.1 億ドル（2030）、CAGR 8.1% | ウェアラブルパッチ（完成品） | Grand View Research https://www.grandviewresearch.com/industry-analysis/wearable-patch-market |

- 注意: ストレッチャブル市場の数字は、調査会社によって 1 桁以上ずれている（4 億ドル規模と 50 億ドル規模）。GMI のページは企業シェアの記述にも食い違いがある。官公庁の統計は見つからなかった。
- SAM の絞り込み（数字は作らない）: この研究がそのまま取れるのは、ACF 市場の大部分を占めるディスプレイ用の COG・FOG 接合ではない。デクセリアルズが 74% を持ち、細かいピッチと量産での信頼性が求められる領域だからである。取れるのは、**伸縮・皮膚貼付デバイスの「柔らかい配線と硬いチップ・FPC の接続部」**だけである。当面の買い手は、大学・企業の研究開発部門と、医療パッチ・e-textile の試作を受けるメーカーに限られる。この部分の市場規模を示す出典は見つからなかった。

## 3. 競合と実装例

| 企業・技術 | 内容 | この研究を使うと何が違うか |
|---|---|---|
| 3M 導電性接着転写テープ 9703 | Z 軸導通のアクリル粘着テープ。厚さ約 50 µm、貼付に 15 psi 以上の圧力（指やローラー）、導体間隔は最小 0.4 mm、伸縮性の記載なし https://multimedia.3m.com/mws/media/66235O/3m-electrically-conductive-adhesive-transfer-tape-9703.pdf | 常温で使える点は同じ。今回は 1/100 以下の厚さで、加圧が要らず、500% 伸びても切れず、通気する。ただし接続抵抗と長期信頼性のデータで負けている可能性があり、比べられない |
| デクセリアルズ（ディスプレイ用 ACF、世界シェア 74%） | 熱圧着型。マイクロ LED 向けの粒子整列型も展開 https://dempa-digital.com/article/690139 , https://monoist.itmedia.co.jp/mn/articles/2411/27/news097.html | 熱と圧力が不要で伸縮する。ただし主戦場（ディスプレイ）では競合しない |
| Liquid Wire（米） | 液体金属で印刷する伸縮回路。2020 年に Series A で 1,000 万ドル調達、医療パッチ向けにパイロットラインを持つ https://prnewswire.com/news-releases/liquid-wire-closes-10-million-series-a-to-bring-stretchable-electronics-technologies-to-the-medical-wearables-industry-301089235.html | 配線そのものを売る会社。今回は「接続部」の材料なので、補完関係にもなりうる |
| Nanoleq（スイス） | 伸縮ケーブル・ドライ電極などの部品。2021 年に Series A で 1,150 万 CHF 調達。その後は自社のウェアラブル製品へ軸足を移した https://www.startupticker.ch/en/news/nanoleq-raises-chf-11-5m-for-their-series-a-investment | 部品供給だけでは事業が広がりにくいことを示す例 |
| Xenoma（東大発） | 伸縮センサー入りの衣服 e-skin。受託開発と製品販売。2017 年に累計 3.8 億円規模を調達 https://thebridge.jp/2017/09/xenoma-jpy200m-funding | 国内で伸縮デバイスを試作する顧客の候補 |
| POSTECH（研究・特許） | 室温・高解像度の柔らかい ACF（Adv. Funct. Mater. 2025） https://www.nature.com/nature-index/article/10.1002/adfm.202516217 。伸縮 ACF の米国特許 US12424347B2 https://patents.google.com/patent/US12424347B2/en | 同じ課題で先に特許を取っている。今回の強みは 300 nm の薄さと通気性で、特許上の住み分けは未確認 |

- 参入の余地（誰が、なぜ既存のものでは足りないか）: 伸縮デバイスの研究者や皮膚貼付デバイスの試作者である。理由は 2 つある。熱圧着型の ACF は熱と圧力で薄膜素子や生体を傷める（理研プレス）。粘着型の Z 軸テープは厚く、伸縮・通気の記載がない（3M データシート）。伸縮回路の分野でも、変形しても接続を保つ界面材料は「中核技術が未確立」とされている（POSTECH, 2021 https://iconnect007.com/article/129000/interfacing-stretchable-circuits-for-deformable-devices-and-displays/129003/flex ）。課題があることは出典で言える。一方で、その顧客数と支払意思は出典で確かめられなかった。

## 4. ビジネスモデル

1. **材料のサンプル販売＋受託接合（試作サービス）**: 研究機関向けの材料キット販売と、受託試作を組み合わせる。参考は Xenoma の法人向け受託開発（https://thebridge.jp/2017/09/xenoma-jpy200m-funding ）。払うのは大学・企業の研究開発部門で、案件ごとに払う。粗利は受託で取るが、人手に比例するので伸びにくい。
2. **部品・材料の量産供給**: Liquid Wire がパイロットラインを持ち、医療パッチメーカーに伸縮回路を供給する形（https://prnewswire.com/news-releases/liquid-wire-closes-10-million-series-a-to-bring-stretchable-electronics-technologies-to-the-medical-wearables-industry-301089235.html ）。完成品メーカーが部材費として払う。粗利は量で出るが、量産設備と顧客の認定（生体適合性・信頼性）が前提になる。
3. **技術ライセンス**: 大手 ACF メーカー（デクセリアルズ、レゾナック等）に実施権を許諾する形。理研の制度上は、スタートアップはまず通常実施権を受ける（https://www.riken.jp/collab/startup/index.html ）。再許諾には理研の確認が必要で、スタートアップが取れる取り分は小さい。
- 立ち上げの順番（仮に進めるなら）: ライセンス相談 → 研究機関向けのサンプル・受託 → 医療パッチ・e-textile メーカー 1〜2 社と共同評価 → 量産供給またはライセンスへ移る。

## 5. 提供の形

1. **試作キット（フィルム＋接合手順書）**: 大学・企業の研究者が、伸縮配線に小型チップや FPC を常温で貼り付ける試作に使う。
2. **受託接合サービス**: ウェアラブルの医療パッチや e-textile の開発会社が、皮膚に貼る試作品の接続部を外注する。
3. **ロール材での部材供給（将来）**: 皮膚貼付センサーのメーカーが、生産ラインで電極と配線、チップと配線の接合に使う。

## 6. 技術スタック

- 材料: 銀ナノワイヤ分散液、SEBS エラストマー、エタノール（理研プレス）
- プロセス: パターン化スプレー塗布（円盤状の配置）、含浸・成膜、膜厚制御（約 300 nm）、将来はロールツーロール化
- 評価: 4 端子法の接続抵抗、伸縮疲労試験機、水蒸気透過率（JIS/ASTM）、高温高湿試験、生体適合性（ISO 10993 系の試験は外注）
- 実装: 伸縮基板（SEBS、ポリウレタン、パリレン）、薄膜 LED・センサー、FPC
- 設備: クリーンブース、スプレーコーター、引張試験機。理研の研究室の設備を空き時間に使える制度あり（https://www.riken.jp/collab/startup/index.html ）

## 7. 規模の分類

**small**。試作キットと受託接合の MVP であれば、スプレー塗布と評価の設備、数人、数千万円の規模で始められる。理研の設備を使える制度もある。ただし医療パッチ向けの量産供給まで進むと、量産ラインと顧客認定が要り、資金規模は大きくなる。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 熱と圧力で薄膜素子や生体を傷めること、伸縮時に接続部が壊れることは課題として示されている。ただし主な顧客は研究開発部門で、量産でお金を払う顧客の課題の強さは確かめられない | https://www.riken.jp/press/2026/20260919_1/index.html , https://iconnect007.com/article/129000/interfacing-stretchable-circuits-for-deformable-devices-and-displays/129003/flex |
| 市場規模と成長 | △ | ACF 全体は 18 億ドル（2022）、ストレッチャブル全体は 50 億ドル（2025）で成長している。ただし取れるのは伸縮デバイスの接続部というごく一部で、規模の出典はない。調査会社間の差も大きい | https://www.gminsights.com/industry-analysis/anisotropic-conductive-film-market , https://www.gminsights.com/industry-analysis/stretchable-electronics-market |
| 競合と差別化 | △ | 300 nm・無加圧・500% 伸長・通気という組み合わせの既製品は見当たらない（3M 9703 は 50 µm・要加圧）。差別化ははっきりしている。一方、POSTECH が近い構成の伸縮 ACF で先に米国特許を取っている | https://multimedia.3m.com/mws/media/66235O/3m-electrically-conductive-adhesive-transfer-tape-9703.pdf , https://patents.google.com/patent/US12424347B2/en |
| 技術の成熟度（TRL） | × | TRL 3〜4 程度（研究室でのデモ）。接続抵抗の絶対値、高温高湿・汗での信頼性、量産プロセスが開示されていない。実証ピッチは 500 µm。生体親和性と耐環境性は今後の課題と明記されている。医療パッチ部材として売れる段階にない | https://www.riken.jp/press/2026/20260919_1/index.html |
| 必要な資金と期間 | △ | 試作キットなら数千万円で始められる。部材として採用されるには、信頼性と生体適合性の評価、顧客の認定に年単位の時間がかかる（期間の出典はない） | https://www.riken.jp/collab/startup/index.html |
| 規制・法務 | △ | 材料そのものは医療機器ではない。ただし皮膚貼付の医療パッチに組み込まれる場合、顧客側で生体適合性の評価が要る。銀ナノワイヤの生体親和性は研究側でも今後の課題とされている | https://www.riken.jp/press/2026/20260919_1/index.html |
| 知財とライセンス | △ | 理研の特許出願の有無は確認できなかった。理研からは原則として通常実施権（独占は要相談）。POSTECH の US12424347B2 との抵触確認が必要 | https://www.riken.jp/collab/startup/index.html , https://patents.google.com/patent/US12424347B2/en |
| 販売チャネル | △ | 研究機関へは直販・展示会で届く。量産はウェアラブル・医療パッチメーカーへの採用活動が要り、時間がかかる | https://thebridge.jp/2017/09/xenoma-jpy200m-funding |
| 収益性（単価・継続性） | △ | 研究用サンプル・受託は単発で規模が小さい。継続収入は量産で採用されてから。Nanoleq も部品供給から自社製品へ軸足を移している | https://www.startupticker.ch/en/news/nanoleq-raises-chf-11-5m-for-their-series-a-investment |
| 主なリスクと打ち手 | △ | リスクは、信頼性データの不足、特許の抵触、量産化の失敗、買い手が研究用途にとどまることの 4 つ。打ち手は、理研との共同研究で信頼性データを取る、FTO 調査、1 社との共同評価から始めること | https://www.riken.jp/collab/startup/index.html |

### 結論

差別化そのもの（300 nm・常温無加圧・500% 伸長・通気）は出典で確かめられた。しかし技術の成熟度は研究室でのデモの段階にとどまる。接続抵抗・信頼性・生体親和性・量産性のデータがなく、買い手がお金を払う量産用途に届かないため × とした。取れる市場（伸縮デバイスの接続部）の規模も出典で示せない。以上から、現時点では **no-go** とする。理研が信頼性データや特許の状況を公開した段階、あるいは企業との共同評価が始まった段階で再検討する価値がある。
