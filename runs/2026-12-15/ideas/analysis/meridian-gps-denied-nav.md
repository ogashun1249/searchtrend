# meridian-gps-denied-nav 事業性分析（2026-12-15）

判定: **no-go**　規模: **small**

## 1. 研究の中身
- 内容: 地上ロボットの RGB-D カメラ映像と航空写真（オルソ画像）を、それぞれ「線」（畑の縁・小道）と「点」（木・ベンチ）の地図に変換し、走行距離・旋回の記録（オドメトリ）に沿って照合して、GNSS なしで自己位置を推定する。事前学習も、その場所向けの追加学習もしない。市街地ではなく自然環境（公園・野営地・森）を対象にしている。 出典: https://news.mit.edu/2026/no-gps-no-problem-1210 , https://arxiv.org/abs/2606.06312
- 実証: 四輪ローバーで、どの試験環境でも実位置から約 2 m 以内（MIT ニュース）。論文では約 20 km の走行で平均軌跡誤差 2.5 m。試験には自動運転データセット、公園・キャンパス、野営地、オフロードを含む。衛星画像の季節が違っても（葉あり/なし）動いた。野営地では約 1.5 年前の航空写真でも試している。 出典: https://news.mit.edu/2026/no-gps-no-problem-1210 , https://arxiv.org/abs/2606.06312 , https://acl.mit.edu/meridian_website/
- 新しい点: 従来の cross-view 位置推定は市街地向けで、道路や建物を見分けるための学習が要る。Meridian は自然環境で学習なしに動く（MIT ニュース）。
- 資金: 米陸軍研究所（ARL）とシンガポール国防科学技術庁（DSTA）。 出典: https://news.mit.edu/2026/no-gps-no-problem-1210
- ライセンス: コードは https://github.com/mit-acl/meridian にあり、**BSD-3-Clause**（商用利用可）。依存は PyTorch（GPU）、DINOv2 ViT-G/14 + NetVLAD の VPR モデルなど。ROS2 ラッパーは「coming soon」。データセットは未公開（「Coming Soon」）で、ライセンス不明。 出典: https://github.com/mit-acl/meridian , https://acl.mit.edu/meridian_website/
- 特許: 出願の有無は確認できなかった。DINOv2 重みの利用条件は今回は確認していない。

## 2. 市場
| 数字 | 範囲 | 出典 |
|---|---|---|
| 12.417 億ドル（2026）→ 33.804 億ドル（2034）、CAGR 13.3%。2025 年は 10.854 億ドル | GNSS 拒否下の **UAV** ナビゲーション（慣性、視覚、地形照合、SoOP、天測/地磁気。ハード・ソフト・統合サービス） | https://www.fortunebusinessinsights.com/gnss-denied-uav-navigation-market-119803 |
| 1.783 億ドル（2026）→ 4.380 億ドル（2036）、CAGR 9.4% | GPS 拒否下の **ドローン**代替ナビゲーション（軍事・産業・点検・物流 UAV） | https://www.futuremarketinsights.com/reports/gps-denied-drone-alternative-navigation-market |
| 8.596 億ドル（2024）→ 14.809 億ドル（2030）、CAGR 9.5% | UAV ナビゲーション全体（GNSS 受信機などのハードを含む） | https://www.marketsandmarkets.com/Market-Reports/uav-drone-navigation-market-189356853.html |
| 177.3 億ドル（2025）→ 562.6 億ドル（2030）、CAGR 26.0%（同じページのメタ記述には 166 億ドル（2024）→ 510 億ドル（2029）という別の数字もある） | 農業ロボット全体（ドローン、搾乳、無人トラクター、収穫ロボット等） | https://www.marketsandmarkets.com/Market-Reports/agricultural-robot-market-173601759.html |

- 調査会社によって「GPS が使えない環境のドローン航法」の数字は約 7 倍違う（FBI 12.4 億ドル vs FMI 1.8 億ドル、ともに 2026 年）。どちらも **空中機（UAV）** が対象で、Meridian が対象とする **地上ロボット** の数字ではない。
- 地上ロボット向け「GNSS が使えない環境の自己位置推定」に限った市場の数字は見つからなかった。
- SAM（言葉で絞り込む）: 樹冠の下や谷筋など GNSS が不安定な自然環境で、メートル級の位置で足りる地上ロボットの自己位置推定ソフト。具体的には (a) 防衛用 UGV（妨害下の運用）、(b) 林業・山林巡回・捜索救助などの不整地ロボット。農業ロボットの大半は開けた圃場で RTK 測位を使うため、この SAM には入りにくい（後述）。

## 3. 競合と実装例
| 名前 | 内容 | この研究との違い |
|---|---|---|
| Overland AI | 軍用のオフロード自律走行（IBEX, ULTRA, 後付けキット SPARK、ソフト OverDrive）。GPS なしで不整地を走る。2026-12 に Series B 3.6 億ドル（評価額 15 億ドル）、累計 5 億ドル超、受注 2.3 億ドル超。顧客は米陸軍・海兵隊・特殊作戦部隊。 https://geekwire.com/2026/overland-ai-raises-360m-to-hit-1-5b-valuation-as-it-plans-new-factory-for-autonomous-military-vehicles | 防衛用 UGV の「GPS なしで走る」はすでに大きく資金を集めた企業が製品化している。Meridian が足すのは、航空写真に対する絶対位置の補正（学習なし）だけ。Overland 社がどう自己位置を取っているかは公開情報では分からなかった。 |
| Vermeer | 光学カメラ/赤外カメラと Nvidia 上の AI で、2D/3D 地図と照合するドローン向け VPS。Series A 1,000 万ドル + SBIR/AFWERX 700 万ドル超。ウクライナ軍、Lockheed Martin、Northrop Grumman が利用。 https://dronelife.com/2025/10/23/vermeer-secures-10-million-series-a-to-advance-gps-free-drone-navigation-for-defense-and-dual-use-applications/ | 上空から下を見るドローン向け。Meridian は地上からの視点と航空写真を合わせる（見え方が大きく違う、より難しい問題）。地上ロボットにはここが差になる。 |
| Skyline Nav AI（ボストン、2020 年創業） | ドローン向けの視覚測位 Pathfinder。ソフトのライセンスか、ハードモジュール（最安 1,000 ドル/台）。顧客は米空軍、NASA、米陸軍、BAE Systems など。 https://dronelife.com/2026/09/25/skyline-nav-ai-drone-navigation-without-gps/ | 同上。価格の目安（1,000 ドル/台）が分かる参考例。 |
| CMU Robotics Institute（研究） | 地上ロボットと衛星画像の照合による位置推定、季節をまたぐ照合、BEV 合成によるオフロード位置推定。 https://ri.cmu.edu/publications/gnss-denied-ground-vehicle-localization-for-off-road-environments-with-birds-eye-view-synthesis , https://ri.cmu.edu/publications/vision-based-robot-localization-across-seasons-and-in-remote-locations | 研究段階で、同種の手法が複数ある。Meridian は「学習なし」「点と線の基本形状」が違いだが、技術的な参入障壁は大きくない（コードは BSD で誰でも使える）。 |

- 差別化の評価: 地上視点 × 自然環境 × 学習なし、という組み合わせは製品としてはまだ見当たらない（地上ロボット向けの商用品は今回の検索で見つからず）。ただしコードが BSD 公開なので、技術そのものは独占できない。また最も需要が強い防衛では、大きな資金を持つ企業がすでに GPS なしでの走行を実現している。

## 4. ビジネスモデル（参考例）
1. **ソフトライセンス + ハードモジュール販売**（Skyline Nav AI）: 機体メーカーや防衛主契約者がソフトを買って載せるか、1,000 ドル程度のモジュールを買う。粗利はソフトが高く、モジュールは製造原価で薄まる。立ち上げは SBIR などの政府研究資金 → 主契約者との共同評価 → 量産契約、の順。 https://dronelife.com/2026/09/25/skyline-nav-ai-drone-navigation-without-gps/
2. **政府研究資金で開発 → VC 資金 → 防衛向け販売**（Vermeer）: SBIR/AFWERX で 700 万ドル超を得てから Series A。払うのは国防機関と主契約者。 https://dronelife.com/2025/10/23/vermeer-secures-10-million-series-a-to-advance-gps-free-drone-navigation-for-defense-and-dual-use-applications/
3. **車両 + 後付け自律キット + ソフト**（Overland AI）: 車両と後付けキットを売り、軍の調達契約（初期 約 2,000 万ドル、のち 2,500 万ドルへ拡大）で伸ばす。工場が要る大規模モデル。 https://geekwire.com/2026/overland-ai-raises-360m-to-hit-1-5b-valuation-as-it-plans-new-factory-for-autonomous-military-vehicles

小さく始めるなら 1 の「ソフト SDK を台数ライセンスで売る」型が現実的。ただし民間の買い手（林業・巡回ロボットのメーカー）は台数が少なく、単価も分からない。

## 5. 提供の形
1. **ロボットメーカー向け SDK / ROS2 ノード**: 不整地ロボット（林業・山林巡回・捜索救助）のメーカーが、GNSS が途切れたときの位置の補正として組み込む。航空写真の取り込みと前処理を含む。
2. **後付けの位置推定モジュール**（RGB-D カメラ + GPU ボード）: 既存の UGV にのせ、推定位置を NMEA 等で出す。Skyline の 1,000 ドル級モジュールが比較対象。
3. **オフライン地図の準備サービス**: 作業区域の航空写真/ドローン空撮から「線と点」の地図を作って配信する。1 と組み合わせる。

## 6. 技術スタック
- 本体: Meridian（BSD-3-Clause、Python + C++ + PyTorch）、VPR モデル（DINOv2 ViT-G/14 + NetVLAD）
- ロボット側: RGB-D カメラ、車輪/視覚オドメトリ、ROS2、組み込み GPU（Jetson 等）
- 地図: 公開衛星画像、ドローン空撮のオルソ画像。日本では国土地理院のコンテンツ（出典明示・加工表示が条件、基本測量成果の複製は申請が必要） https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html
- 位置の融合: GNSS / IMU / オドメトリとのポーズグラフ最適化

## 7. 規模の分類: small
コードが BSD で公開されており、ローバーと GPU があれば数人・数千万円規模で MVP（SDK と実地評価）は作れる。ただし主な買い手である防衛に本格参入するなら、輸出管理・調達対応・実戦評価が必要になり、大企業か防衛特化の資金力が要る。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | × | 課題が強いのは防衛（電波妨害）。小さなチームが届く民間では、樹冠の下でも RTK が 88.5〜100% Fix を保った計測例がある（GNSS 機器メーカー社員による少数の計測で、真値がない比較）。民間の自然環境で「GNSS が使えず困っている、2.5 m で足りる」顧客は確かめられなかった。 | https://discourse.openrobotics.org/t/how-much-rtk-fix-do-your-outdoor-robots-keep-under-tree-canopy-field-data-and-a-test-design/59222 , https://arxiv.org/abs/2606.06312 |
| 市場規模と成長 | △ | UAV 向けは 1.8〜12.4 億ドル（2026）で年 9〜13% 成長と出ているが、どれも空中機向けの数字。地上ロボット向けの数字は見つからなかった。 | https://www.fortunebusinessinsights.com/gnss-denied-uav-navigation-market-119803 , https://www.futuremarketinsights.com/reports/gps-denied-drone-alternative-navigation-market |
| 競合と差別化 | △ | 地上視点と航空写真の照合を学習なしで行う商用品は見当たらない。ただしコードは公開で誰でも使え、防衛 UGV は Overland AI（累計 5 億ドル超）が GPS なしで走行を実現済み。 | https://github.com/mit-acl/meridian , https://geekwire.com/2026/overland-ai-raises-360m-to-hit-1-5b-valuation-as-it-plans-new-factory-for-autonomous-military-vehicles |
| 技術の成熟度（TRL） | △ | 約 20 km の実地走行で平均 2.5 m（TRL 4〜5 の目安）。ROS2 ラッパー未公開、データセット未公開、処理時間・計算資源の公表なし。 | https://arxiv.org/abs/2606.06312 , https://github.com/mit-acl/meridian |
| 必要な資金と期間 | △ | MVP は小資本で可能。防衛向けは参考例で政府研究資金 700 万ドル超 + Series A 1,000 万ドル規模。 | https://dronelife.com/2025/10/23/vermeer-secures-10-million-series-a-to-advance-gps-free-drone-navigation-for-defense-and-dual-use-applications/ |
| 規制・法務 | △ | 航法関連の品目は米 EAR カテゴリ 7 の対象になりうる（7D611 は 7A611/7B611 専用ソフト、ITAR の対象にもなりうる）。日本でも外為法の該非判定が要る（本件の具体的な該当性は未確認）。航空写真は出典・加工表示などの利用条件に従う。 | https://open-gov.usebase.io/eccn/7/7D611 , https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html |
| 知財とライセンス | △ | コードは BSD-3-Clause で商用可。特許出願の有無、依存モデルの重みの利用条件、データセットのライセンスは未確認。 | https://github.com/mit-acl/meridian |
| 販売チャネル | △ | 防衛は主契約者経由（Vermeer、Skyline の顧客が主契約者を含む）で、新規参入には長い評価期間がかかる。民間の不整地ロボットメーカーは数が少ない。 | https://dronelife.com/2026/09/25/skyline-nav-ai-drone-navigation-without-gps/ |
| 収益性（単価・継続性） | △ | 参考はハードモジュール 1,000 ドル/台から。ソフトの単価や継続課金の例は確認できなかった。 | https://dronelife.com/2026/09/25/skyline-nav-ai-drone-navigation-without-gps/ |
| 主なリスクと打ち手 | △ | リスク: 民間の需要が弱いこと、コードが公開で差がつきにくいこと、精度がメートル級なこと。打ち手: 林業・捜索救助などの事業者に GNSS が途切れる頻度と必要な精度を聞き、課題を数字で確かめてから SDK を作る。 | — |

**結論**: × が 1 つ（顧客の課題の強さ）あるため no-go。課題が強い防衛市場は、大きな資金を持つ競合と輸出管理・調達の壁があり、小さく始める余地が見えない。民間で「GNSS が使えず、メートル級で足りる」顧客が見つかれば再検討の余地はある。
