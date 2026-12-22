# 水電解装置の劣化を抑える学習型の運転制御

判定: **no-go** / 規模: **small**

200時間のAEM実験で電圧上昇を約60%抑えた成果は有望だが、数万時間の寿命や大型機への効果は確かめられていない。FEVとEnapterが近い機能をすでに出しており、既存のものでは足りない顧客を出典つきで示せなかった。導入済み設備は世界で4GW超と小さく、装置メーカーを通さない販売経路も見つからなかった。

## 1. 研究の中身
- 物理情報ニューラルネットで、電流の変化と運転履歴からセル電圧（短期の変動と長期の劣化）を予測する。そのモデルを環境にして強化学習が電流密度と状態間の移行の速さを決める。判断は15分ごと（https://news.mit.edu/2026/mit-engineers-use-ai-reduce-wear-and-tear-green-hydrogen-production-1222）。
- 対象は陰イオン交換膜（AEM）型。200時間の実験で、電気代だけで決める従来の制御に比べ、平均セル電圧の上昇を約60%抑えた。水素生産量の推定は同程度（https://news.mit.edu/2026/mit-engineers-use-ai-reduce-wear-and-tear-green-hydrogen-production-1222）。
- 電気代が高い時も完全には止めず、小さな待機電流を保つ運転が多かった（https://news.mit.edu/2026/mit-engineers-use-ai-reduce-wear-and-tear-green-hydrogen-production-1222）。
- 研究者の Ju Li 氏自身が、この改善だけではグリーン水素の拡大には足りないかもしれないと述べている（https://news.mit.edu/2026/mit-engineers-use-ai-reduce-wear-and-tear-green-hydrogen-production-1222）。
- 論文本文（https://www.nature.com/articles/s44286-026-00478-w ）は開けなかった。セルの大きさ、試行数、コードの公開、特許、利用条件は未確認。
- 助成に NSF の STTR Phase I（2528067）がある（https://api.crossref.org/works/10.1038/s44286-026-00478-w）。STTR は小規模企業と研究機関の共同を前提とする制度なので、研究者側に事業化の動きがある可能性がある（推測。企業名は未確認）。

## 2. 市場
- 導入量: 世界の水電解の導入容量は2025年に倍増して4GWを超えた。増加は主に中国の大型案件。建設中は2.5GW超で2026年稼働予定、うち欧州が約2GW（https://www.iea.org/reports/global-hydrogen-review-2026/production）。
- 逆風: 2030年までの計画は10Mt減って27Mt。最終投資決定は2025年に0.8Mt/年を下回った（https://www.iea.org/reports/global-hydrogen-review-2026/production）。
- 装置市場の金額は調査会社で大きく違う。どちらも装置の市場で、制御ソフトの市場ではない。
  - MarketsandMarkets: 2025年20.8億ドル、2031年144.8億ドル、年平均38.2%（https://www.marketsandmarkets.com/PressReleases/electrolyzers.asp）
  - Grand View Research: 2023年4.891億ドル、2030年523.223億ドル、年平均94.9%（同じページの別の箇所では95.2%）（https://www.grandviewresearch.com/industry-analysis/electrolyzer-market-report）
- 矢野経済研究所は世界の累積導入容量が2035年に300GWを超えると見る（https://www.yano.co.jp/market%5Freports/C68103400）。IEAが示す計画の縮小と合わせて読む必要がある。
- 日本: 2030年の導入目標は15GW。公表例は進工業 小浜工場（2024年6月）、住友ゴム工業 白河工場（2025年4月稼働）など。16MW級のモジュールを需要家に設置する計画もある（2025年7月時点、https://www.meti.go.jp/shingikai/sankoshin/green_innovation/energy_structure/pdf/029_06_00.pdf）。国内の累積導入量は確認できなかった。
- そのまま取れる市場（SAM）: 電気代や再エネに合わせて出力を変え、かつ制御の変更を許せる AEM 型の設備。4GW超の全体よりずっと狭い。金額の出典はなく、推計しない。

## 3. 競合と実装例
- **FEV**: PEM・AEM・SOEC 対応の PLC 制御ソフト。劣化を減らす運転戦略と劣化予測をうたい、AEM 向けの劣化状態に基づく最適制御の実績を挙げる。性能の数値と価格は非公開（https://www.fev.com/app/uploads/2026/08/FEV_ER_IntelligentElectrolyzerControlSW.pdf）。
- **Enapter**: AEM 装置のメーカー。自社機にAI制御を無線更新で配る。約360顧客、270万運転時間のデータを持つ（2025年3月、https://enapter.com/en/press-release/enapter-presents-the-worlds-first-ai-powered-electrolyzer/）。
- **Pulsenics**: 計測器とAIで劣化を追跡し、故障を早期に知らせる。Endua の装置に商用導入（2025年、https://h2-tech.com/news/2025/10-2025/pulsenics-and-endua-to-deploy-ai-powered-electrolyzer-monitoring-for-green-h2/）。資金調達額は確認できなかった。
- 検索結果の題名だけで見つけたもの（本文は未確認）: Siemens の監視ソフト（https://www.siemens.com/en-us/industries/chemicals/hydrogen/electrolyzer-condition-monitoring/ ）、ABB のエネルギー管理（https://new.abb.com/news/detail/97316/abb-launches-energy-management-system-for-green-hydrogen-to-bring-production-cost-down-by-up-to-20-percent ）。
- **差別化**: 実験データから学習し、劣化と電気代を同時に見て運転を決める点は新しい。日本の中小規模の設備、複数メーカーの混在という切り口も考えたが、「FEV や装置メーカーの機能では足りない」と示す出典は見つからなかった。既存品があるからではなく、余地を具体的に言えないため × とした。

## 4. ビジネスモデル
1. 装置メーカーが払う形: ソフトの提供と適合・試運転の役務（例: FEV、https://www.fev.com/app/uploads/2026/08/FEV_ER_IntelligentElectrolyzerControlSW.pdf）。適合作業は人手がかかり、粗利は低くなりやすい（推測）。
2. 装置に組み込んで更新で配る形（例: Enapter、https://enapter.com/en/press-release/enapter-presents-the-worlds-first-ai-powered-electrolyzer/）。装置メーカーが自分で行う場合に有利。
3. 計測器と解析ソフトの組み合わせ（例: Pulsenics、https://h2-tech.com/news/2025/10-2025/pulsenics-and-endua-to-deploy-ai-powered-electrolyzer-monitoring-for-green-h2/）。
- どれも価格は非公開で、「誰がいくら払うか」は確かめられなかった。
- 進めるなら順番は、メーカーとの共同試験、提案だけのソフト、自動制御。

## 5. 提供の形
- 装置メーカーのPLCに組み込む制御モジュール（15分ごとに電流の目標値を出す）
- 水素製造事業者向けに、制御はせず運転計画を提案するWebアプリ
- 試験設備を持つ研究所・メーカー向けの劣化予測モデル作成ツール

## 6. 技術スタック
- PyTorch（物理情報ニューラルネット）
- Gymnasium 互換の環境と強化学習ライブラリ
- OPC UA / Modbus によるPLC接続
- 時系列データベース
- 電力の市場価格データ
- 安全範囲を守る上下限制御
- 実機の長期運転データ

## 7. 規模の分類
small。装置を作らずソフトだけで試作できるため。ただし長時間の実機試験は、装置を持つ相手と組む前提になる（費用の出典はなく、自分の見立て）。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 劣化は実在の課題で、製品寿命の目安は2020年時点でAEM型0.5万時間、PEM型5〜8万時間（経産省資料）。ただし寿命延長にいくら払うかを示す出典は見つからなかった。 | https://www.meti.go.jp/shingikai/sankoshin/green_innovation/energy_structure/pdf/029_06_00.pdf |
| 市場規模と成長 | × | 世界の導入容量は2025年に倍増して4GW超だが、増加は主に中国の大型案件。2030年までの計画は10Mt減って27Mtになった。制御ソフトだけの市場規模は確認できず、装置市場の一部にとどまる。 | https://www.iea.org/reports/global-hydrogen-review-2026/production |
| 競合と差別化 | × | FEVはAEMを含む劣化考慮の制御ソフトと、AEM向けの劣化状態に基づく最適制御の実績を掲げ、Enapterは自社AEM機へAI制御を無線更新で配る。学習方式の違いはあるが、既存のものでは足りない顧客を出典つきで示せなかった。 | https://www.fev.com/app/uploads/2026/08/FEV_ER_IntelligentElectrolyzerControlSW.pdf |
| 技術の成熟度 | △ | 200時間のAEM実験まで。TRL 4前後と推定（自分の見立て）。セルの大きさと試行数はMITの記事になく、他方式や大型スタックでの実証は確認できていない。 | https://news.mit.edu/2026/mit-engineers-use-ai-reduce-wear-and-tear-green-hydrogen-production-1222 |
| 必要な資金と期間 | △ | ソフトの試作は小さく始められるが、方式や機種ごとの劣化データと実機の長時間試験が要る。金額の出典はない。 | https://news.mit.edu/2026/mit-engineers-use-ai-reduce-wear-and-tear-green-hydrogen-production-1222 |
| 規制・法務 | △ | 水素設備の運転に介入するため、高圧ガス保安などの確認が必要になりうる。今回は出典で確認していない。 | 出典なし（未確認） |
| 知財とライセンス | △ | 特許、コードの公開、利用条件は確認できなかった。NSFのSTTR Phase I（2528067）の助成があり、研究者側が自ら事業化を進める可能性がある（推測）。 | https://api.crossref.org/works/10.1038/s44286-026-00478-w |
| 販売チャネル | × | 制御を書き換えるには装置メーカーの協力と保証条件の調整が要ると考えられる（推測）。Enapterのようにメーカー自身がAI機能を配る例があり、第三者が入る経路を示せなかった。 | https://enapter.com/en/press-release/enapter-presents-the-worlds-first-ai-powered-electrolyzer/ |
| 収益性 | △ | FEV、Enapterとも価格は非公開で、単価の相場を確かめられなかった。導入先の数が限られ、継続課金の積み上げも見込みにくい。 | https://www.fev.com/app/uploads/2026/08/FEV_ER_IntelligentElectrolyzerControlSW.pdf |
| 主なリスクと打ち手 | △ | 200時間の効果が数万時間続く保証がない。打ち手は、装置メーカーとの共同試験で長期データを得てから製品化すること。 | https://news.mit.edu/2026/mit-engineers-use-ai-reduce-wear-and-tear-green-hydrogen-production-1222 |

## 見直す条件
- 数千時間以上、または大型スタックで効果が示される。
- 装置メーカーが第三者の制御ソフトを受け入れる公開事例や、価格の相場が出る。
- 日本で出力変動型の設備の導入量が増え、統計で確かめられる。
