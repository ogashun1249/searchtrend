# hrl-icephobic-coating: 受動型の着氷防止コーティング（HRL Laboratories / IBM）

判定: **no-go**（scale: **large**）

## 1. 研究の中身
- 一次情報: IBM Research のブログ「How next-gen icephobic surface coatings keep machines running」（著者 Matthew Marwick）。https://research.ibm.com/blog/how-next-gen-icephobic-surface-coatings-keep-machines-running
  - 組成は親水性の PEG 約75% と疎水性の PFPE 約25%。平滑なポリウレタンの下地の上に、厚さ約100マイクロメートルで塗る（同ブログ）。
  - 未コーティングのアルミと比べて、氷の付着力が「1,000倍超」下がったとある（同ブログ）。試験条件の記載はない。
  - 砂・雨・雹への耐性はうたっているが、**耐久性や摩耗の数値はない**。定期的な塗り直しが必要とも書かれている（同ブログ）。
  - 次の段階は、外部の製造業者が作れるようにする量産化、実機大のロールの製造、試験車両への搭載。協力先は名前の出ていない航空宇宙の顧客（同ブログ）。
  - 用途の例は航空機の翼、風車のブレード、着氷しやすいセンサー（同ブログ）。
- **新しさに疑問がある**: ブログの表示日は 2026-12-08 だが、ページのメタデータは 2021-02-09 になっている（WebFetch の結果）。元論文は ACS Applied Materials & Interfaces の 13巻35号 42005 ページ（scout 記載の URL。https://pubs.acs.org/aamick/article/13/35/42005/412744/Dual-Component-Passive-Icephobic-Coatings-with ）で、DOI は acsami.1c15634（Zenodo の写し https://zenodo.org/records/7289024 ）。巻号と DOI から見て、2021年の論文と考えられる。論文本体は取得できなかった。2026年の新しい成果は「航空宇宙の顧客と実機大で製造した」という進捗だけで、方式そのものは約5年前のもの。
- 知財: HRL は関連する特許 US 11,247,228 B2「Methods for Fabricating Transparent Icephobic Coatings…」を持っている（出願 2018-10-29、登録 2022-02-15、発明者に Nowak ら）。内容は、低表面エネルギーのポリマーと吸湿性材料を 10nm〜10µm で相分離させるもの。https://patentimages.storage.googleapis.com/6c/f7/5c/efbf2faeca8743/US11247228.pdf 。ライセンスの条件は公開されていない。

## 2. 市場
調査会社によって数字が大きく違う（範囲の定義も違う）。
| 数字 | 範囲 | 出典 |
|---|---|---|
| 4.24億ドル（2025年）→5.68億ドル（2030年）、CAGR 6.0% | 世界の anti-icing coating（基材別、自動車・建設・通信・再エネ） | https://www.mordorintelligence.com/industry-reports/anti-icing-coating-market |
| 約12.5億ドル（2023年）→約83億ドル（2032年）、CAGR 23.4%超 | 世界の anti-icing coating（疎水性、ポリマーなど。最大の用途は自動車） | https://www.gminsights.com/industry-analysis/anti-icing-coating-market |
| 6〜10億ドル（2026年）→18.6〜31.1億ドル（2036年）、CAGR 12% | 風車ブレード・送電線・航空機向けの超撥水、着氷防止、電熱コーティング（除氷液と機械式は除く） | https://www.meticulousresearch.com/meticulous-next/anti-icing-coatings-outlook-2026-2036 |

- SAM の絞り込み: この研究がそのまま狙えるのは、「寒冷地の風車ブレード」と「航空機・無人機の翼や機体」の受動型コーティングに限られる。Meticulous は、普及の転換点を2032年ごろとしている。その条件は「風車ブレードと送電線で、複数の冬にわたる耐久性を実証すること」で、航空は FAA/EASA の着氷認証しだいとしている（同出典）。HRL は耐久性の数値をまだ出していないので、SAM は**まだ立ち上がっていない**とみるのが妥当。
- 風車の着氷による発電量の損失（%）は、出典で確かめられなかった。IEA Wind Task 19 には損失の算定方法のページしかない（https://iea-wind.org/task19/t19icelossmethod/ ）。

## 3. 競合と実装例
- 塗料の大手と専業: PPG、DuPont、AkzoNobel、Henkel、NEI Corporation、NanoSonic、Cytonix、CG2 Nanocoatings、Helicity Technologies、HygraTek、Opus Materials Technologies、Oceanit など（Mordor と GMI の企業一覧）。
- 風車メーカーの塗料: Gamesa は2014年に風車向けの着氷防止塗料を発表している（https://offshorewind.biz/2014/04/17/gamesa-launches-innovative-anti-icing-paint-for-wind-turbines ）。
- 公的機関の技術ライセンス: NASA の Durable Anti-Icing Coatings（https://technology.nasa.gov/patent/LAR-TOPS-381 ）、Fraunhofer IGB、TWI icelip（scout 記載）。
- 大学発スタートアップ: ヒューストン大学発の Surfellent など（https://www.uh.edu/innovation/news/stories/2024/uh-startup-receives-patent-anti-icing-technology.php 。本文は取得できず、検索結果のタイトルだけで確認）。
- 差別化: HRL の主張は「上層が摩耗しても性能が続く」「付着力が1,000倍超下がる」の2点。ただし**耐久性の数値がなく、他社品との同じ条件での比較もない**。「1,000倍」の基準は未コーティングのアルミで、競合のコーティングではない。出典で確かめられる差別化はない。

## 4. ビジネスモデル（参考例）
1. 技術ライセンス（特許＋配合）: NASA のライセンスプログラム（LAR-TOPS-381）。塗料メーカーが一時金とロイヤリティを払う。粗利は高いが、件数は少ない。HRL 自身が「外部の製造業者向けに量産化」と書いているので、本体はこの形になるとみられる。
2. 機能性塗料の販売（OEM が採用）: Gamesa の着氷防止塗料のように、ブレードの製造工程で塗る。風車 OEM が材料費として払う。継続収入は塗り直しのときに入る。
3. 塗布サービスと保守（周辺事業）: 既設の風車に、ロープアクセスやドローンで塗る・塗り直す。発電事業者がサービス料を払う。HRL のブログが「定期的な塗り直しが必要」としているので、継続収入にはなる。ただし材料の供給は HRL 側の判断しだい。
- 立ち上げの順番（大企業の場合）: 材料ライセンスの取得 → 風洞・着氷チャンバーでの評価 → 寒冷地サイトで複数の冬の実証 → OEM による採用、または補修市場への参入。

## 5. 提供の形
1. 風車ブレードの前縁に塗る受動型の着氷防止塗料（OEM の新造時の工程、または既設機の補修塗装）。寒冷地のウィンドファームで、冬季の停止や出力低下を減らす。
2. 無人機（UAV）や航空機の翼・センサー窓に貼るロール状のフィルム。HRL が「実機大のロール」と書いている形で、防衛や航空宇宙の顧客向け。
3. 周辺（小さなチーム）: SCADA データから着氷による損失を推定し、コーティングの効果を検証する分析サービス。ただし IEA Task 19 の算定方法が公開されており、それ単体では差別化できない。

## 6. 技術スタック
- 材料: PEG（親水性）と PFPE（疎水性）のブロック系、ポリウレタンの下地、相分離の制御（特許 US11247228）
- 製造: ロールツーロールの塗工、スプレー塗装、硬化工程
- 評価: 着氷付着力の試験（遠心・せん断）、着氷風洞、雨滴エロージョン試験、砂・雹の衝撃試験、UV・耐候試験
- 実証: 寒冷地の風車での複数シーズンの比較（SCADA による出力比較、IEA Task 19 の損失算定方法）
- 認証: 航空は FAA/EASA の着氷認証の枠組み、風車は OEM の材料認定

## 7. 規模の分類
**large**。材料の量産、複数の冬にわたる実地試験、航空の認証、PFAS 規制への対応、そして特許を持つ HRL（IBM 傘下）からのライセンス取得が必要になる。数人の規模で MVP を作れる性質のものではない。周辺の塗布サービスや分析サービスは小さなチームでもできるが、材料を自社で選べず、差別化の源泉を持てない。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 着氷は風車の所有者にとって認識されたコスト。航空では着氷が運航停止（地上での除氷）の原因になる | https://www.meticulousresearch.com/meticulous-next/anti-icing-coatings-outlook-2026-2036 , IBM ブログ |
| 市場規模と成長 | △ | 調査会社によって 4億〜12.5億ドル、CAGR 6〜23% と大きく違う。風車・航空に絞った SAM は2032年ごろに立ち上がる見込み | Mordor / GMI / Meticulous（上記） |
| 競合と差別化 | × | 大手塗料メーカーや専業が多数ある。HRL の優位は耐久性の数値がなく、基準が未コーティングのアルミで、同じ条件での比較がない | https://www.mordorintelligence.com/industry-reports/anti-icing-coating-market , IBM ブログ |
| 技術の成熟度 | × | TRL 5 前後の目安。2021年の論文から5年たっても、次は「試験車両に載せる」段階。耐久性データは未公開で、塗り直しが必要 | IBM ブログ, https://zenodo.org/records/7289024 |
| 必要な資金と期間 | × | 量産化、複数の冬の実証、航空の認証が必要で、数年かかる（金額の出典はない） | https://www.meticulousresearch.com/meticulous-next/anti-icing-coatings-outlook-2026-2036 |
| 規制・法務 | △〜× | 組成の約25%が PFPE（パーフルオロポリエーテル）。ECHA が 2026-03 に EU の包括的な PFAS 制限の支持を出し、塗料も対象になる。最大の市場は欧州。PFPE が対象に入るか、適用除外があるかは未確認 | https://www.european-coatings.com/news/markets-companies/echa-backs-eu-wide-restriction-on-pfas-in-coatings-and-beyond/ |
| 知財とライセンス | × | HRL が特許（US11247228）を持ち、ライセンスの条件は非公開。第三者は使えない | https://patentimages.storage.googleapis.com/6c/f7/5c/efbf2faeca8743/US11247228.pdf |
| 販売チャネル | △ | 風車 OEM や航空宇宙の顧客による採用が必要。HRL はすでに航空宇宙の顧客と組んでいる | IBM ブログ |
| 収益性 | △ | 塗り直しで継続収入はあるが、単価の出典はない | IBM ブログ |
| 主なリスクと打ち手 | △ | 実地の耐久性が不明なこと、PFAS 規制、ライセンスを得られないこと。打ち手は、PFPE を使わない配合の検討、寒冷地での比較実証を先に行うこと | 上記 |

× が4つあるため **no-go**。中核は約5年前の研究の進捗報告で、耐久性の数値も競合との比較もなく、特許は HRL が持っている。大企業が本体として取り組む場合でも、PFAS 規制と、複数の冬の耐久性データが出るまで判断を保留するのが妥当。

## 確かめられなかったこと
- 元論文の本文（ACS は取得失敗、Zenodo の PDF は読めなかった）。付着強度の kPa 値、摩耗の回数、資金源
- IBM ブログの本当の公開日（表示は 2026-12-08、メタデータは 2021-02-09）
- PFPE が EU の PFAS 制限の対象になるか、適用除外があるか
- HRL のライセンスの方針と、航空宇宙の顧客の名前
- 風車の着氷による発電量の損失率、塗布サービスの単価
- 競合スタートアップの資金調達額（WebFetch の上限に達したため）
