# boric-acid-lignin-pulping 事業性検討

判定: **no-go**（scale: **large**）

一次情報の Nature 論文ページ（https://www.nature.com/articles/s41586-026-11372-z ）は、このセッションでは取得に失敗し読めなかった。そのため、同じ研究のプレプリント（Research Square、2026-02-11、補足資料 PDF）と EPFL Infoscience の書誌情報をもとに確かめた。Nature 掲載版と数値が違う可能性がある。

## 1. 研究の中身
- 題名（プレプリント）: "Reversible lignin stabilization in traditional aqueous pulping conditions using boric acid"。著者は EPFL（Luterbacher 研）、UBC（Rojas）、Empa（Nyström）。https://infoscience.epfl.ch/entities/publication/2f810220-b561-4606-ad53-d3a1e6263d8c
- 新しい点: 従来の「リグニンファースト」法は有機溶媒が前提で、既存のパルプ工程には合わなかった。この研究では、通常の水系アルカリ蒸解（130〜180°C、pH 13〜14）でホウ酸がリグニンの β-O-4 ジオールと可逆的に結合し、リグニンの縮合を抑える。酸性化すると保護が外れる（同上）。
- 示された数値（すべてラボ規模）:
  - ホウ酸の回収率は 99.7% 超。リグニンは木材用接着剤に使え、モノフェノール収率は「ホウ酸なしの約3倍」。グルカンの 95% をクラフト並みのセルロース繊維として、キシランの 80〜90% を純度 96% 超で回収（Infoscience 要旨）。
  - 補足資料の値: カバノキの脱リグニン率は約 97%（ソーダ法の対照は約 95%）。水素化分解のモノマー収率は乾燥木材あたり約 2.6%（対照は約 1.2%）。反応器は 100 mL と 1 L（カバノキ 120 g）。https://assets-eu.researchsquare.com/files/rs-8286892/v1/52bdb3d4d7106ce856249215.pdf
  - パルプの品質: 漂白カバノキの引張指数は 19.9 Nm/g で、カバノキクラフトの 27.9 を下回る。漂白スプルースは 34.4 で、針葉樹クラフトの 24.2 を上回る。白色度は 79.0%（カバノキクラフト 83.5%）と 76.5%（針葉樹クラフト 83.0%）で、どちらもクラフトより低い（同 PDF）。
  - 経済性評価（TEA）とライフサイクル評価（LCA）は、補足資料には見当たらない（同 PDF）。
- 実験はソーダ法（NaOH）系で行われた。要旨は Na2S を「一部置き換えられる可能性」に触れるだけで、クラフト工場の薬品回収サイクル（回収ボイラー）にホウ素を入れたときの影響は示されていない（Infoscience 要旨）。
- ライセンス・特許: プレプリント、Infoscience のどちらにも特許の記載は見当たらなかった。利益相反の記載は確認できなかった。同じ研究室の先行技術（アルデヒド補助分画 AAF）は、スピンオフの Bloom Biorenewables が事業化している（https://www.venturekick.ch/Bloom-Biorenewables-raises-CHF-13M-for-sustainable-materials-development ）。

## 2. 市場
| 数字 | 範囲 | 出典 |
|---|---|---|
| 世界の木材パルプ生産は 1億8,900万トン（2024年、前年比 +3%） | 木材パルプ全体（量） | FAO https://www.fao.org/newsroom/detail/global-forest-products-trade-and-production-show-signs-of-recovery-in-2024/en |
| 2033年に 20.4億ドル、年平均成長率 5.2%（2026〜2033） | リグニン製品全体（リグノスルホン酸が最大） | Grand View Research https://www.grandviewresearch.com/press-release/global-lignin-market |
| 10.0億ドル（2025）→ 15.8億ドル（2035）、年平均成長率 4.69% | リグニン製品全体 | GM Insights https://www.gminsights.com/industry-analysis/lignin-market |
| クラフトリグニン 1.15億ドル（2026）、年平均成長率 9.20% | クラフトリグニン | GM Insights（同上） |
| 年平均成長率 7% 超（2025〜2030）。上位5社でシェア約 90% | クラフトリグニン製品 | Mordor Intelligence https://www.mordorintelligence.com/industry-reports/kraft-lignin-products-market |

- 調査会社によって、リグニン全体の規模は 10億〜20億ドル規模と幅がある。基準年と製品の範囲の違いによる。
- SAM（この研究が直接取れる市場）: 化学パルプ工場が回収ボイラーで燃やしているリグニンのうち、外販できる「低縮合リグニン」と、そこから作るフェノール系モノマー。具体的には、接着剤のフェノール代替や芳香族化学品の原料。いまの外販リグニン市場（上の数億〜20億ドル規模）より大きくなる可能性はある。ただし、それにはパルプ工場の工程変更が前提で、数字を作れる根拠はない。

## 3. 競合と実装例
- **Valmet LignoBoost**: 黒液からクラフトリグニンを析出させるプラントを工場に納入している。Domtar Plymouth は 2013年稼働で年 2.5万トン、Stora Enso Sunila は 2015年稼働で年 5万トン。https://www.valmet.com/insights/articles/up-and-running/new-technology/PEERS1stLignoBoostPlants/ 。差別化: LignoBoost が取り出すのは縮合したクラフトリグニン。この研究は蒸解の段階で縮合を防ぐので、モノマー化しやすいリグニンが得られる。
- **Stora Enso Lineo**: Sunila で作ったクラフトリグニンを、フェノール代替の接着剤やアスファルト用バインダーとして販売。造粒設備に 1,400万ユーロを投資した。https://www.storaenso.com/en/newsroom/regulatory-and-investor-releases/2020/12/stora-enso-invests-in-production-line-for-granulated-lignin 。差別化: 品質の高いリグニンなら、より高く売れる用途（モノマー）に回せる可能性がある。
- **Södra / Stora Enso**: 年 25万トン規模のクラフトリグニン設備を 2027年完成予定と報じられている。https://tech.eu/2025/05/13/sweden-s-lignin-industries-raises-3-9m-to-scale-bio-based-plastic-alternative-derived-from-trees/
- **Bloom Biorenewables**（EPFL スピンオフ、AAF 法）: シリーズAで 1,300万スイスフランを調達。Breakthrough Energy Ventures、Amcor Ventures などが出資。https://www.venturekick.ch/Bloom-Biorenewables-raises-CHF-13M-for-sustainable-materials-development 。同じ研究室の技術で、溶媒系の専用プラント型。差別化: この研究は既存の水系アルカリ工程に後付けできる点を狙っている。
- **Lignin Industries**（スウェーデン）: リグニン系熱可塑性樹脂 Renol を開発し、390万ユーロを調達。https://tech.eu/2025/05/13/sweden-s-lignin-industries-raises-3-9m-to-scale-bio-based-plastic-alternative-derived-from-trees/ 。リグニンを買う側（需要家）の例。
- **日本: 改質リグニン**（森林総研など、スギ由来）: 林野庁が FY2025 に事業化の可能性調査（FS）を実施した段階で、商用化は確認できない。https://www.rinya.maff.go.jp/j/press/ken_sidou/260128.html
- 参入の余地: 既存のクラフト工場に後付けしてリグニンの質を上げる技術は、まだ空いている。ただし担い手になれるのは、パルプ大手かプラントメーカー（Valmet 型）に限られる。

## 4. ビジネスモデル
1. **プロセス技術のライセンス＋プラント納入**（例: Valmet LignoBoost。上の URL）: 払うのはパルプ工場。プラント代と技術料を払う。粗利はエンジニアリング部分から出る。立ち上げは、パイロット → 1号機の実証 → 横展開の順。
2. **パルプ工場によるリグニン製品の外販**（例: Stora Enso Lineo。上の URL）: 払うのは接着剤・樹脂メーカー。工場の副産物を製品として売る。設備投資は工場側が負う。
3. **大学スピンオフ＋VC＋戦略投資家**（例: Bloom Biorenewables。上の URL）: 初号機をつくる資金を VC と事業会社から集める。売上の前に長い実証期間がある。
- 価格（リグニンのトン単価）の公開出典は確認できなかったため、単価は書かない。

## 5. 提供の形
1. 既存の化学パルプ工場（ソーダ／クラフト）向けの改造パッケージ: ホウ酸の添加、酸析、ホウ酸回収のユニット。工場の技術部門が、回収ボイラーの負荷を下げる目的とリグニン外販の目的で導入する。
2. 低縮合リグニンとフェノール系モノマーの製品販売: 合板・木材用接着剤メーカーが、フェノールの代わりに使う。
3. 広葉樹（カバノキなど）原料の新設バイオリファイナリー: セルロース、キシラン、リグニンを全部売る型。

## 6. 技術スタック
- 化学プロセス: アルカリ蒸解槽（連続式／バッチ式）、ホウ酸の添加・回収（酸性化、晶析または液循環）、リグニン析出・ろ過（LignoBoost 型の設備）
- 下流: リグニンの水素化分解（金属触媒、水素）でモノマーにする、接着剤配合
- 計測・制御: 黒液の分析（カッパー価、ホウ素濃度）、プロセスシミュレーション（Aspen 等）、TEA と LCA
- データ: パルプの品質試験（引張、白色度、ろ水度）、薬品回収サイクルの物質収支

## 7. 規模の分類
**large**。数人・数千万円規模で MVP にあたるものを作れない。実証には、パルプ工場の蒸解・薬品回収設備かパイロットプラントが必要になる。参考に、リグニン造粒設備だけで 1,400万ユーロかかっている（Stora Enso、上の URL）。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 工場は回収ボイラーのボトルネック解消とリグニン外販に関心があり、実際に投資している（Domtar、Sunila）。ただし、この方式を求める声は確認できない | https://www.valmet.com/insights/articles/up-and-running/new-technology/PEERS1stLignoBoostPlants/ |
| 市場規模と成長 | △ | 外販リグニンは 10億〜20億ドル規模、年 5〜9% 成長。パルプ全体は 1.89億トンと大きいが、取れる額は工程変更の後でないと立たない | GVR / GMI / FAO（上の URL） |
| 競合と差別化 | △ | 「既存工程に後付けで縮合を防ぐ」点は LignoBoost や AAF と違う。ただし、担い手はパルプ大手かプラントメーカーに限られる | 上の各 URL |
| 技術の成熟度 | × | 1 L 反応器のラボ規模（TRL 3 程度が目安）。TEA と LCA がない。クラフトの薬品回収サイクルとの統合も、パルプの白色度低下（カバノキ 79.0% 対 83.5%）や引張の低下（カバノキ）の解決も示されていない | https://assets-eu.researchsquare.com/files/rs-8286892/v1/52bdb3d4d7106ce856249215.pdf |
| 必要な資金と期間 | × | パイロットから工場実証まで、数十億円規模と数年が要る見込み（Stora Enso の造粒設備だけで 1,400万ユーロ）。数字は類例からの推定で、この方式の見積もりはない | https://www.storaenso.com/en/newsroom/regulatory-and-investor-releases/2020/12/stora-enso-invests-in-production-line-for-granulated-lignin |
| 規制・法務 | △ | ホウ酸は EU で生殖毒性区分 1B に分類され、SVHC として提案された経緯がある。工場での取り扱い管理が要る。パルプや食品接触用途（包装）へのホウ素の残留は確かめられていない | https://echa.europa.eu/documents/10162/eda75e03-fdd8-4256-81e8-73d59b0647e5 |
| 知財とライセンス | △ | 特許の有無は確認できなかった。同じ研究室の AAF はスピンオフが事業化しており、この方式の実施権がどこに行くかは不明 | https://www.venturekick.ch/Bloom-Biorenewables-raises-CHF-13M-for-sustainable-materials-development |
| 販売チャネル | △ | パルプ大手とプラントメーカー（Valmet 等）を通すしかなく、新規参入者には狭い。上位5社でシェア約 90% | https://www.mordorintelligence.com/industry-reports/kraft-lignin-products-market |
| 収益性 | △ | モノマー収率は乾燥木材あたり約 2.6% で、量は小さい。リグニン単価の公開データは確認できず、採算を判断できない | 補足資料 PDF（上の URL） |
| 主なリスクと打ち手 | △ | リスクは、薬品回収サイクルとの不適合、パルプ品質の低下、ホウ素の規制。打ち手は、パルプ大手や研究機関との共同パイロットで TEA と LCA を先に出すこと | — |

### 結論
× が2つ（技術の成熟度、必要な資金と期間）あるため **no-go**。いまはラボ規模の基礎研究段階で、パルプ大手やプラントメーカーが共同研究として追うテーマにとどまる。新規事業として参入できる余地は、出典では確かめられなかった。判定を変える条件は、パイロット規模での実証、クラフト回収サイクルとの統合結果、TEA の公開の3つ。

## 出典
- https://www.nature.com/articles/s41586-026-11372-z （取得失敗のため未読）
- https://infoscience.epfl.ch/entities/publication/2f810220-b561-4606-ad53-d3a1e6263d8c
- https://assets-eu.researchsquare.com/files/rs-8286892/v1/52bdb3d4d7106ce856249215.pdf
- https://www.fao.org/newsroom/detail/global-forest-products-trade-and-production-show-signs-of-recovery-in-2024/en
- https://www.grandviewresearch.com/press-release/global-lignin-market
- https://www.gminsights.com/industry-analysis/lignin-market
- https://www.mordorintelligence.com/industry-reports/kraft-lignin-products-market
- https://www.valmet.com/insights/articles/up-and-running/new-technology/PEERS1stLignoBoostPlants/
- https://www.storaenso.com/en/newsroom/regulatory-and-investor-releases/2020/12/stora-enso-invests-in-production-line-for-granulated-lignin
- https://www.venturekick.ch/Bloom-Biorenewables-raises-CHF-13M-for-sustainable-materials-development
- https://tech.eu/2025/05/13/sweden-s-lignin-industries-raises-3-9m-to-scale-bio-based-plastic-alternative-derived-from-trees/
- https://www.rinya.maff.go.jp/j/press/ken_sidou/260128.html
- https://echa.europa.eu/documents/10162/eda75e03-fdd8-4256-81e8-73d59b0647e5
