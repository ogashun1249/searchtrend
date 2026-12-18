# ucl-iodine-aqueous-battery 事業性の検証

判定: **no-go**／規模: **large**（調査日 2026-12-18）

## 1. 研究の中身
- 内容: UCL 化学科の Guanjie He 教授（責任著者）と Ruwei Chen 博士（筆頭著者）のチームが、水系亜鉛ヨウ素電池の電解液を設計し直した。ヨウ素1個あたり2電子でなく4電子をやり取りする反応（I⁻/I₂/I⁺）を安定させた。これまでは腐食性が強く高価な、ハロゲンを多く含む高濃度電解液が必要だったが、それを使わずに済む点が新しい。論文は Nature（s41586-026-11282-0）。資金は ERC Starting Grant（UKRI が保証）。出典: https://www.ucl.ac.uk/news/2026/nov/breakthrough-opens-new-possibilities-safer-water-based-batteries
- 電解液の構成: 水和の強い（kosmotropic）陰イオンとして硫酸イオン、極性陰イオンとして酢酸イオン、反応性の高いヨウ素種を捕まえる求核剤として尿素・アセトアミド・ピリジン・ニコチンアミドを使う。出典: https://taiyangnews.info/technology/ucl-develops-halogen-free-electrolyte-for-aqueous-batteries
- 数値:
  - ヨウ素の理論容量は 211 → 422 mAh/g と2倍になる。
  - Zn-I₂ セルの容量維持率は、1 A/g・1,000 サイクルで 96%、2 A/g・2,000 サイクルで 94%。
  - Al-I₂ 電池にも同じ考え方を広げたが、数値は報じられていない。
  - 出典: https://taiyangnews.info/technology/ucl-develops-halogen-free-electrolyte-for-aqueous-batteries
- 実証の範囲: 試したのはコインセルとパウチセルまで。大型化や、実際の運用条件での試験はこれからだと著者自身が述べている。出典: https://interestingengineering.com/energy/zinc-iodine-battery-retains-nearly-all-capacity-over-1000-cycles-in-new-study 、https://www.ucl.ac.uk/news/2026/nov/breakthrough-opens-new-possibilities-safer-water-based-batteries
- 確かめられなかったこと:
  - セル単位のエネルギー密度（Wh/kg・Wh/L）、クーロン効率、セル電圧。報道にも UCL 発表にも載っておらず、Nature 本文は取得できなかった。
  - 特許出願の有無と、UCL Business を通じたライセンスやスピンアウトの有無。UCL の発表は特許にもスピンアウトにも触れていない。
- 位置づけ: 4電子 Zn-I₂ 電池という考え方は 2021 年の Nature Communications 論文で既に出ている（https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7794333/ ）。今回の新しさは「ハロゲンを多く含む電解液を使わずに4電子反応を安定させた」電解液の設計にある。

## 2. 市場
| 数字 | 範囲 | 出典 |
|---|---|---|
| 2025年の世界の蓄電池導入量 108 GW（前年比 約+40%、うち系統用 約87 GW） | 世界の蓄電池導入量（国際機関の統計） | https://www.iea.org/commentaries/battery-storage-is-scaling-up-and-taking-on-a-larger-system-role |
| 2025年 1,206.9億ドル → 2034年 2,621.5億ドル（2026〜34年の CAGR 10.18%） | 定置用エネルギー貯蔵の全体。揚水発電（2025年に52.35%）とリチウムイオンを含む | https://www.fortunebusinessinsights.com/stationary-energy-storage-market-110450 |
| 2024年 10億ドル → 2029年 20億ドル（CAGR 13.6%） | 亜鉛電池の全体。一次電池（Kodak・Duracell など）も含み、定置用に限らない | https://www.marketsandmarkets.com/PressReleases/zinc-battery.asp |

- 2社の数字は対象の範囲がまったく違うため、比べられない。前者には揚水発電が入り、後者には乾電池が入る。
- SAM の絞り込み:
  - この研究がそのまま入れるのは、定置用の中でも「リチウムイオンの火災リスクを避けたい場所」に限られる。都市部の建物内、データセンターの近く、住宅や集合住宅の屋内などで、燃えにくい水系電池が評価される場面である。
  - 系統用の大型案件の大半はコストで選ばれ、LFP が強い。2025年の定置用パック価格は平均 70ドル/kWh、最安の LFP セルは 36ドル/kWh だった（https://about.bnef.com/insights/clean-energy/new-record-lows-for-battery-prices/ ）。
  - したがって、SAM は全体市場のごく一部にとどまる。

## 3. 競合と実装例
- **Eos Energy Enterprises（米、亜鉛系の定置用電池）**
  - 2025年第3四半期の売上は 3,050万ドル、受注残は 6.444億ドル、パイプラインは 226億ドル（約91 GWh）。一方で売上総損失は 3,390万ドルあった。出典: https://investors.eose.com/news-releases/news-release-details/eos-energy-enterprises-delivers-highest-company-quarterly
  - 米 DOE の融資も受けている。出典: https://www.energy.gov/lpo/eos
  - 2026年第3四半期の決算見出しでは、売上は前年比 +171%、粗利率は 58ポイント改善とある。出典: https://finviz.com/news/416632/eos-energy-enterprises-reports-third-quarter-2026-revenue-of-827-million-up-171-year-over-year-with-gross-margin-improving-58-percentage-points （本文は開いておらず、見出しのみで確認）
  - 亜鉛系の電池は、量産で先行する企業ですら長く赤字が続いていたことになる。
- **Redflow（豪、亜鉛臭素フロー電池）**: 増資できず、2024年10月18日に事業を停止した。管財人は事業を引き継ぐ買い手を見つけられなかった。出典: https://www.energy-storage.news/flow-battery-maker-redflow-out-of-business-with-administrators-unable-to-find-buyer/
- **Alsym Energy（米、リチウムを使わない定置用電池）**: 2024年に 7,800万ドルを調達した（Tata Limited・General Catalyst 主導）。出典: https://www.businesswire.com/news/home/20240403675138/en/Alsym-Energy-Announces-78M-Funding-Round-Led-by-Tata-Limited-and-General-Catalyst
- **亜鉛ポリヨウ化物のフロー電池（米スタートアップ）**: 320 Wh/L をうたう発表がある。出典: https://www.pv-magazine.com/2025/09/29/u-s-startup-unveils-zinc-polyiodid-redox-flow-battery-with-energy-density-of-320-wh-l/ （本文はリダイレクトで取得できず、社名も未確認）
- **LFP 定置用蓄電池（CATL・BYD など）**: 実際の競合はこれで、2025年の定置用パック価格は 70ドル/kWh（BNEF、上記 URL）。
- 差別化:
  - 従来の2電子 Zn-I₂ 電池と比べると、正極の理論容量が2倍で、腐食性のハロゲン電解液も要らない。これは本当の差別化である。
  - しかし、事業で戦う相手は LFP と Eos である。セル単位のエネルギー密度・コスト・寿命を同じ条件で比べたデータは公開情報になかった。
  - 研究室レベル（1,000〜2,000 サイクル）の結果では、LFP の定置用で一般的な数千サイクル以上の寿命と同じ土俵で比べられない。
  - 以上から、「顧客にとっての差別化」は現時点で言えない。

## 4. ビジネスモデル（参考例）
1. **ハードウェア販売＋長期保守（Eos 型）**
   - 電力会社・IPP・大口需要家が、MWh 単位で電池システムを買う。
   - 粗利は量産効率で決まる。Eos ですら 2025年は売上総損失だった（上記 IR）。
   - 立ち上げの順番は、パイロットライン → 実証案件 → DOE 融資などの公的資金 → 量産工場。
2. **電解液・材料ライセンス（UCL の技術移転を想定）**
   - 既存の電池メーカーが、電解液の配合のライセンス料かロイヤルティを払う。
   - 粗利は高いが、相手が採用するまでに数年の検証が要る。
   - UCL が特許を持っているかは確認できなかった。
3. **蓄電サービス（Energy Storage as a Service）**
   - 施設に設置し、月額や電力量に応じた料金で回収する。
   - 資本を多く使うので、プロジェクトファイナンスが前提になる。
   - 実例の出典は今回取れていない。

## 5. 提供の形
1. 屋内に置ける燃えにくい定置用蓄電ユニット（数十 kWh〜）。都市部のビル・データセンター・病院の設備担当者が、消防や保険の制約からリチウムイオンを置きにくい場所で、ピークカットや非常用に使う。
2. 住宅や集合住宅向けの屋内蓄電池。太陽光と組み合わせ、施主や管理組合が安全性を重視して選ぶ場面。
3. 電解液添加剤や電解液そのものを、Zn-I₂ やヨウ素系フロー電池のメーカーに供給する（B2B の材料事業）。

## 6. 技術スタック
- 材料: 亜鉛負極、ヨウ素を担持した炭素正極、硫酸塩・酢酸塩・求核剤（尿素・ニコチンアミド等）を含む水系電解液、セパレータ。
- 製造: パウチセル・角形セルの組立ライン、電解液の調合設備、化成・検査設備。
- システム: BMS（セル電圧・温度の監視、SOC 推定）、PCS（パワーコンディショナ）、EMS（ピークカットや需給調整の制御ソフト）、クラウド監視。
- 評価: 長期サイクル試験の設備、安全試験（UL 9540A 相当の火災伝播試験など。採用時に求められる可能性が高い）。

## 7. 規模の分類
**large**。研究段階はコインセルとパウチセルまでで、大型セル化・量産ライン・長期の信頼性試験が要る。先行する Eos も公的融資と大型調達を重ねてなお赤字だったため、数人・数千万円規模で MVP を作れる領域ではない。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 蓄電池の導入は伸びている（2025年に 108 GW）。燃えにくさを求める需要もあるが、主な購買の基準はコスト | https://www.iea.org/commentaries/battery-storage-is-scaling-up-and-taking-on-a-larger-system-role |
| 市場規模と成長 | ○ | 定置用貯蔵全体で CAGR 約10%。ただし SAM は狭い | https://www.fortunebusinessinsights.com/stationary-energy-storage-market-110450 |
| 競合と差別化 | × | 2電子 Zn-I₂ に対する優位はある。しかし LFP（定置用パック 70ドル/kWh）や Eos と同じ条件で比べたデータがない | https://about.bnef.com/insights/clean-energy/new-record-lows-for-battery-prices/ |
| 技術の成熟度（TRL） | × | コインセル・パウチセルでの実証で、TRL 3〜4 程度（目安）。大型化と実運用条件での試験は未実施 | https://interestingengineering.com/energy/zinc-iodine-battery-retains-nearly-all-capacity-over-1000-cycles-in-new-study |
| 必要な資金と期間 | × | 量産まで数年と数十億円以上が見込まれる（Eos の DOE 融資、Alsym の 7,800万ドル調達が参考）。Redflow は資金が尽きて事業を停止した | https://www.energy-storage.news/flow-battery-maker-redflow-out-of-business-with-administrators-unable-to-find-buyer/ |
| 規制・法務 | △ | 系統連系、電気用品・安全規格（UL 9540 系）、国内では消防法上の蓄電池設備の扱いが関わる。水系であることは有利に働く可能性があるが、国内の基準への当てはめは未確認 | https://www.fdma.go.jp/pressrelease/houdou/items/230328_yobou_1.pdf （内容は未確認） |
| 知財とライセンス | △ | UCL が特許を出願しているか、ライセンスを提供するかは不明。4電子 Zn-I₂ の考え方には先行文献がある | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7794333/ |
| 販売チャネル | △ | 電力会社・IPP・EPC 経由の長い営業サイクル。実績のない化学系の電池は、銀行や保険の審査を通りにくい | https://www.energy-storage.news/flow-battery-maker-redflow-out-of-business-with-administrators-unable-to-find-buyer/ |
| 収益性（単価・継続性） | × | LFP の価格下落（2025年に定置用パックが前年比 −45%）で単価の余地が小さい。先行の Eos も売上総損失だった | https://investors.eose.com/news-releases/news-release-details/eos-energy-enterprises-delivers-highest-company-quarterly |
| 主なリスクと打ち手 | △ | ヨウ素の流出と容量の低下が課題として残る（報道）。打ち手は、材料ライセンスに絞る、既存メーカーと共同開発する、など | https://taiyangnews.info/technology/ucl-develops-halogen-free-electrolyte-for-aqueous-batteries |

× が4つあるため、**no-go**。Nature 掲載に値する化学の進歩だが、事業として参入できる余地は現時点の出典では確かめられなかった。大型セルでの実証、セル単位のエネルギー密度とコストの公開、UCL のライセンス方針の公表がそろえば、再検討の対象になる（材料ライセンスの形）。
