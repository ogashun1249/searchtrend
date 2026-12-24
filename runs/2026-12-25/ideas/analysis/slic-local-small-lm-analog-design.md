# SLIC: 社内で動く小型モデルによるアナログ回路の寸法最適化

**判定: no-go（規模: small）**

研究は確かで試しやすいが、売りの「社内で動く」はCadenceやChipNexusが、寸法の最適化はSynopsysが数百のPVTコーナー込みで提供済みと説明しており、既存製品で足りない顧客を出典つきで示せなかった。商用PDKの未学習トポロジでの達成率は49.9%で、PVT検証・レイアウト・増幅器以外は未対応、商用の最適化ツールとの比較もない。競合と差別化、技術の成熟度が×のため no-go。

## 1. 研究の中身
- 内容: 40億パラメータの小型モデルに、回路シミュレータの結果を見ながら寸法を何度も直す作業を強化学習で教える。MIT、Analog Devices、IBM Researchの研究。（https://arxiv.org/html/2611.13452）
- 新しさ: 途中のターンごとのシミュレーション結果を、学習の評価と次に進む候補の選択の両方に使う。41種の増幅器の課題集も公開した。（https://arxiv.org/html/2611.13452）
- ライセンス: コードはApache-2.0（https://github.com/slic-agent/slic-agent）、モデルもApache-2.0（https://huggingface.co/slic-agent/slic-models）、論文はCC BY 4.0（https://arxiv.org/html/2611.13452）。特許は未確認。
- 必要な計算資源: MITは「ノートPCで動く」と説明する（https://news.mit.edu/2026/ai-driven-technique-could-help-engineers-design-analog-chips-faster-and-less-expensive-1123）。一方、公開コードの評価手順は80GBのGPU 1枚を前提にしている（https://github.com/slic-agent/slic-agent）。

### 評価実験の中身

**学習に使った工程（PTM 65nm）での増幅器の寸法最適化（論文の表1・表2）**（用途との一致: partial）

- 問題: 回路の構造（XML）、現在の寸法、4つの目標仕様、シミュレータの結果を渡し、寸法をどう変えるかを答えさせる。8ターン以内に利得・消費電力・帯域・位相余裕の4つを許容差5%で同時に満たせた割合（Pass@1）を測る。
- 比べた条件: 同じ課題で解き手を変えた。SLIC（4B、強化学習あり）、教師データでの学習だけの4B、未調整の4B、DeepSeek-V4.1-Flash Think、GPT-6-Astra、ベイズ最適化（1トポロジあたり96回・192回のシミュレーション）など。課題は学習に使ったトポロジの840件と、未学習の6トポロジの240件。商用のアナログ最適化ツールは比較に入っていない。
- 原文: "At eight turns, Astra achieves higher success at 90.6%, while the locally deployable 4B SLIC-Random policy reaches 87.1%"
- 用途との違い: 寸法調整という作業は同じだが、公開の予測モデル上の増幅器だけで、実務で要るPVT（工程・電圧・温度）のばらつき、雑音、オフセット、レイアウトを含まない。
- 出典: https://arxiv.org/html/2611.13452

**商用のTSMC 65nm PDKへの転用（論文の図2と本文）**（用途との一致: partial）

- 問題: 上と同じ形式の寸法最適化を、商用PDKとCadence Spectreのシミュレーションで解かせ、8ターン以内の4仕様同時達成率を測る。
- 比べた条件: 同じモデル・同じ目標仕様のまま、デバイスモデルをPTM 65nmからTSMC 65nm PDKに変えた。初期の寸法は各工程の有効範囲に合わせた。追加学習はしていない。学習済みトポロジ420件と未学習240件。
- 原文: "SLIC-Random achieves 55.8% ID and 49.9% OOD Pass@1 within eight turns, down from 86.9% and 70.6%"
- 用途との違い: 実際のPDKで動かす点は用途に近いが、顧客のPDKで追加学習した場合の効果は測っておらず、目標仕様もPTM用のまま、PVTの検証もない。
- 出典: https://arxiv.org/html/2611.13452

8ターンでの達成率（https://arxiv.org/html/2611.13452）:

| 解き手 | 学習済みトポロジ | 未学習トポロジ |
|---|---|---|
| SLIC-Random（4B） | 87.1% | 70.6% |
| SLIC-Softmax（4B） | 84.3% | 72.6% |
| GPT-6-Astra | 90.6% | 86.2% |
| DeepSeek-V4.1-Flash Think | 38.6% | 26.7% |
| ベイズ最適化 | 61.6% | 31.8% |

読む時の注意:
- 「大型モデルを上回る」のはDeepSeekに対してで、8ターンではGPT-6-Astraに負けている。上回るのは学習済みトポロジの4ターン時点（74.9%対67.1%）だけ。
- DeepSeekの成績は、時期を分けた2回で35.3%と41.9%と揺れた。論文は、提供側のモデルか推論基盤の変化を反映した可能性を挙げている。
- 商用PDKで下がった理由について、論文は目標仕様がPTM用のままだったことが一因かもしれないと述べるにとどまる。追加学習で回復するかは測っていない。

## 2. 市場

- 世界のアナログIC販売額（WSTS 2026年春季予測）。顧客側の産業の規模で、設計ツールの市場ではない: 2025年 865億ドル、2026年予測 954億ドル（+10.2%）、2027年予測 1,017億ドル（+6.6%）（https://www.jeita.or.jp/japanese/stat/wsts/docs/20260602WSTS.pdf）
- 世界のアナログIC（WSTS 2026年秋季予測の報道）: 2026年予測は前年比 +19.9%（春季の+10.2%から上方修正）（https://eetimes.itmedia.co.jp/ee/articles/2612/15/news047_2.html）
- アナログIC設計向けEDAツール（360iResearch。GIIの販売ページ）: 2025年 49.5億ドル、2032年 92.1億ドル、年9.27%成長（https://www.giiresearch.com/report/ires2162152-eda-tools-analog-ic-design-market-global-forecast.html）
- アナログIC設計向けEDAツール（LP Information）: 2025年 18.44億ドル、2032年 27億ドル、年5.7%成長（2026〜2032年）（https://marketpublishers.com/report/it-technology/other-ict-n-software/global-eda-tools-4-analog-ic-design-market-growth-status-n-outlook-2024-2030.html）
- AI EDA全体（デジタル設計や検証を含む。MarketsandMarkets）: 2026年 42.7億ドル、2032年 158.5億ドル、年24.4%成長（https://marketsandmarkets.com/Market-Reports/ai-eda-market-212473295.html）

アナログ設計向けEDAの2つの推計は2倍以上違う。含める製品の範囲の差かどうかは、公開ページからは分からない。

取れる市場（SAM）: アナログ設計向けEDAのうち、寸法調整の工程だけ。さらに、増幅器を多く設計し、外部のLLMを使えず、大手EDAのAI機能も使っていない会社に限られる。この層の数を示す資料は見つからなかった。

## 3. 競合と実装例

- **Synopsys ASO.ai**: 強化学習による多目的の最適化を既に製品化し、レイアウト後の寄生成分と数百のPVTコーナーを同時に扱うと説明。SLICはPVTもレイアウトも未対応で、この点は劣る。SLICの違いは、判断を文章で説明することと、重みが公開されていること。（https://www.synopsys.com/ai/ai-powered-eda/aso-ai.html）
- **Cadence ViraStack AI Super Agent**: 回路最適化を含み、オンプレミスや閉域での運用と、社内での学習に対応と説明。「社内で動く」はSLIC固有の利点にならない。（https://www.cadence.com/en_US/home/tools/custom-ic-analog-rf-design/virastack-ai-super-agent.html）
- **ChipNexus NEX**: 2026年10月にアナログへ拡張。Cadence・Siemensの既存ツールと連携し、顧客の環境内で動く。寸法最適化の成績は記事にない。SLICは寸法調整に特化した学習済みモデルを持つ点が違う。（https://www.eejournal.com/article/it-had-to-happen-agentic-ai-for-analog-design/）
- **Atrisa（Y Combinator 2026年春）**: アナログ設計のAIエージェント。顧客のツールとPDKを持ち込めると説明。設計から検証まで範囲が広い。SLICは小型の公開モデルで済む点が違う。（https://www.ycombinator.com/companies/atrisa）
- **Siemens Solido Generative & Agentic AI**: カスタムICのシミュレーションとばらつき検証が中心。SLICは寸法の提案を担い、工程が違う。（https://www.siemens.com/en-us/products/ic/solido/solido-generative-agentic-ai/）
- **ジーダット RVT-CircuitSynthesis**: 日本企業による、PDK間の回路移植と寸法の自動調整・パラメータ最適化（2015年の掲載。現在の販売状況は未確認）。SLICは文章で判断を示す点が違うが、日本でも同じ用途の製品が前からあった。（https://mono.ipros.com/product/detail/2000212045）
- **Astrus**: 2026年9月にシリーズA 1,200万ドル。物理設計（配置配線側）が対象で、寸法調整のSLICとは工程が違う。（https://betakit.com/with-new-funding-astrus-prepares-to-automate-one-of-the-biggest-bottlenecks-in-chip-design/）

**参入の余地の検討**
- 社内運用: Cadenceがオンプレミスと社内での学習に対応と説明し（https://www.cadence.com/en_US/home/tools/custom-ic-analog-rf-design/virastack-ai-super-agent.html）、ChipNexusも顧客の環境内で動く（https://www.eejournal.com/article/it-had-to-happen-agentic-ai-for-analog-design/）。
- 日本市場: 課題は確かにある（https://www.jst.go.jp/program/edge-ai-semicon/files/project/JPMJES2515_okada.pdf）が、国内大手が加わる国の研究開発が進行中で、ジーダットにも同じ用途の製品があった（https://mono.ipros.com/product/detail/2000212045）。
- 価格: 小規模な設計会社には大手製品が高すぎる、という仮説はありうる。ただしEDAは価格を公開しておらず（https://newsletter.semianalysis.com/p/eda-market-primer）、裏づける出典がない。

## 4. ビジネスモデル

- **期間ライセンス（EDAの標準的な形）**: Synopsys・Cadenceは売上の70〜83%が期間・購読型（SemiAnalysisの分析）（https://newsletter.semianalysis.com/p/eda-market-primer）
- **公開モデル＋導入支援と社内データでの追加学習**: SLICのコードと重み（Apache-2.0）を土台にする形。この形で売っているアナログ設計の会社の実例は確認できていない（https://github.com/slic-agent/slic-agent）

仮に行うなら、払うのは半導体企業や設計受託会社の設計部門。最初は社内PDKでの検証を有償で受け、効果が出たら年間ライセンスに移す順番になる。検証と追加学習は人手がかかり、当初の粗利は低いと見る（推測）。払う額の根拠になる資料はない。

## 5. 提供の形

- 既存の回路図ツールとSpectre/ngspiceの隣で動く社内サーバー型ソフト。アナログ設計者が目標仕様を入れ、寸法の案と理由を受け取る
- PDKと回路データを預からず、顧客の社内で行う追加学習の受託
- オープンPDKとngspiceを使う大学・研修向けの教材（論文も教育用途に触れているが、支払う顧客は確認していない）

## 6. 技術スタック

- Qwen3.5-4Bを元にしたSLICの公開モデル（Apache-2.0）
- vLLM（モデルの提供）
- ngspice または Cadence Spectre（後者は顧客のライセンス）
- verl系の強化学習コード（GRPO）
- 評価用に80GB GPU 1枚、論文の設定で追加学習するならH100×8（教師あり）とB200×2・約39時間（強化学習）
- 顧客のPDKと回路データ（顧客の社内だけに置く）

出典: https://github.com/slic-agent/slic-agent 、https://arxiv.org/html/2611.13452

## 7. 規模の分類

`small`。公開済みのモデルとコード、GPUサーバーで試作でき、工場や専用チップは要らない。ただしPVTやレイアウトまで含む実用品にするには、試作よりはるかに大きな開発が要る。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | アナログ設計は熟練者の暗黙知に頼り参入障壁が高いとして、国の研究開発で自動化が進められている。ローム、ソニーセミコンダクタソリューションズ、ソシオネクストも分担機関に入る。 | https://www.jst.go.jp/program/edge-ai-semicon/files/project/JPMJES2515_okada.pdf |
| 市場規模と成長 | △ | アナログ設計向けEDAは2025年で18.44億ドルと49.5億ドルの推計があり、2倍以上違う。寸法調整だけの市場の数字は見つからない。 | https://marketpublishers.com/report/it-technology/other-ict-n-software/global-eda-tools-4-analog-ic-design-market-growth-status-n-outlook-2024-2030.html |
| 競合と差別化 | × | 参入の余地を具体的に言えない。売りの「社内で動く」はCadenceとChipNexusが、寸法の最適化はSynopsysが、より広い条件（数百のPVTコーナー）で提供済みと説明している。既存製品では足りない顧客を示す出典も見つからない。 | https://www.synopsys.com/ai/ai-powered-eda/aso-ai.html |
| 技術の成熟度 | × | TRLは3〜4程度と見る。商用PDKの未学習トポロジで49.9%、対象は増幅器だけ。PVT検証・レイアウト・雑音・オフセットは論文が今後の課題としている。 | https://arxiv.org/html/2611.13452 |
| 必要な資金と期間 | △ | 試作は公開コードで始められる。論文の設定での追加学習はH100×8と、B200×2で約39時間。別に商用シミュレータの利用権と、PVT対応の開発が要る。金額の見積もりは出典がなく書かない。 | https://arxiv.org/html/2611.13452 |
| 規制・法務 | △ | PDKは守秘契約の対象。例えばHRLのPDK契約は、第三者のための使用、派生物の作成、同意なしの開示を禁じる。学習したモデルが派生物に当たるかは、ファウンドリごとに確認が要る。先端工程では輸出管理の確認も要る（未調査）。 | https://www.hrl.com/wp-content/uploads/2025/07/PDK-EULA-v.-1.0.pdf |
| 知財とライセンス | ○ | コードとモデルはApache-2.0、論文はCC BY 4.0で、商用利用の道はある。特許出願の有無は確かめていない。同じ条件で競合も使えるため、参入の壁にはならない。 | https://github.com/slic-agent/slic-agent |
| 販売チャネル | △ | アナログ設計はCadence Virtuosoが中心で、解約がほとんどないとされる。その環境に組み込む必要があり、新規の会社には入口が狭い。 | https://newsletter.semianalysis.com/p/eda-market-primer |
| 収益性 | △ | AI機能付きの更新で約20%の増収という大手の例はあるが、既存契約への上乗せで、単体の寸法調整ツールに払う額を示す資料はない。 | https://newsletter.semianalysis.com/p/eda-market-primer |
| 主なリスクと打ち手 | △ | 最大のリスクは、実PDKで既存の最適化ツールに勝てないこと。打ち手は、事業化の前に1つの実PDKで追加学習し、PVT込みで既存ツールと同じシミュレーション回数で比べること。 | https://arxiv.org/html/2611.13452 |

## 判定を見直す条件
- 実際のPDKで追加学習し、PVT込みの達成率が、既存の最適化ツールと同じシミュレーション回数で上回る。
- 既存製品を使えない・使わない設計会社に聞き取り、理由と払える額が確かめられる。

## 確かめられなかったこと
- 各社の製品説明は自社の記述で、第三者の評価ではない。
- MunEDA WiCkeD（寸法最適化の既存製品）は、公式サイトなどが開けず比較に入れていない。
- 競合の価格、PDK契約での学習の扱い（HRL以外）、特許、輸出管理。

## 使った出典

- https://arxiv.org/html/2611.13452
- https://news.mit.edu/2026/ai-driven-technique-could-help-engineers-design-analog-chips-faster-and-less-expensive-1123
- https://github.com/slic-agent/slic-agent
- https://huggingface.co/slic-agent/slic-models
- https://www.cadence.com/en_US/home/tools/custom-ic-analog-rf-design/virastack-ai-super-agent.html
- https://www.synopsys.com/ai/ai-powered-eda/aso-ai.html
- https://www.eejournal.com/article/it-had-to-happen-agentic-ai-for-analog-design/
- https://www.siemens.com/en-us/products/ic/solido/solido-generative-agentic-ai/
- https://www.ycombinator.com/companies/atrisa
- https://betakit.com/with-new-funding-astrus-prepares-to-automate-one-of-the-biggest-bottlenecks-in-chip-design/
- https://mono.ipros.com/product/detail/2000212045
- https://www.jst.go.jp/program/edge-ai-semicon/files/project/JPMJES2515_okada.pdf
- https://www.jeita.or.jp/japanese/stat/wsts/docs/20260602WSTS.pdf
- https://eetimes.itmedia.co.jp/ee/articles/2612/15/news047_2.html
- https://www.giiresearch.com/report/ires2162152-eda-tools-analog-ic-design-market-global-forecast.html
- https://marketpublishers.com/report/it-technology/other-ict-n-software/global-eda-tools-4-analog-ic-design-market-growth-status-n-outlook-2024-2030.html
- https://marketsandmarkets.com/Market-Reports/ai-eda-market-212473295.html
- https://newsletter.semianalysis.com/p/eda-market-primer
- https://www.hrl.com/wp-content/uploads/2025/07/PDK-EULA-v.-1.0.pdf
