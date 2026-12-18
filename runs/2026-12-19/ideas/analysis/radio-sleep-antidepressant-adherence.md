# radio-sleep-antidepressant-adherence 事業化検討

- 研究: "Non-invasive AI biomarker for detecting antidepressant exposure and supporting remote adherence monitoring"（MIT CSAIL / Mass General Brigham / Harvard Medical School、Nature Biomedical Engineering、2026-12-01）
- 判定: **no-go**／規模: **large**

## 1. 研究の中身
- 寝室に置く非接触の無線（電波）センサーで睡眠中の胸の動き（呼吸）を測り、AI モデルでその夜に抗うつ薬を飲んでいたかを推定する。患者は何も記録しなくてよい。出典: https://news.mit.edu/2026/ai-sensor-can-tell-when-someone-takes-an-antidepressant-1209
- データ: 6つのデータセットにある 20,552 人・62,606 夜の睡眠。抗うつ薬を飲んでいた人は約 1,800 人。（同上）
- 精度: 服用した夜と服用していない夜を「約84%」の割合で見分けた。学習に使っていないデータセットでは「87%」。薬の種類別では SSRI が「約90%」、SNRI が「約95%」。三環系は低く、ブプロピオンなどの非定型薬はさらに低い。ベンゾジアゼピン、抗精神病薬、抗てんかん薬、睡眠時無呼吸、体重、うつ病そのものでは誤判定しなかったと報告されている。（同上）
- 限界: 過去のデータを使った後ろ向きの研究で、服薬の有無は「大半が自己申告」。筆頭著者は因果関係を言うには前向き研究が要ると述べている。チームは、本人の明示的な同意を得たうえで、医師・薬剤師が患者と話すときの補助信号として使うべきとしている。研究に関わっていない MGH の Roy Perlis 氏は「実臨床での利用にはまだ準備ができていない」と述べた。（同上）
- 資金提供: Panasonic、KACST、Wistron。（同上）
- 論文: https://www.nature.com/articles/s41551-026-01830-4 （プロキシのため本文を開けず、ライセンス、コードの公開状況、利益相反、特許は確かめられなかった）
- 研究の土台: 同じ研究室は以前から、電波で歩行・呼吸・心拍・睡眠段階を測る装置を作っており、Novartis と治験での利用を評価していた。https://www.csail.mit.edu/news/wireless-health-monitoring-system-shows-promise-clinical-trials
  この技術は、Katabi 教授が共同創業者兼社長を務める Emerald Innovations が「Invisibles」の名前で製薬企業向けに提供している。https://www.biospace.com/article/releases/aspen-neuroscience-to-partner-with-rune-labs-and-emerald-innovations-to-incorporate-both-active-and-passive-digital-health-monitoring-in-trial-ready-cohort-screening-study/
- 知財: 関連する学位論文の利用条件は "In Copyright - Educational Use Permitted" で、CC ライセンスではない。https://dspace.mit.edu/handle/1721.1/164027
  センサーとモデルの権利は MIT と Emerald 側にあるとみるのが自然だが、ライセンス先と特許の状況は確かめられなかった。

## 2. 市場
| 数字 | 範囲 | 出典 |
|---|---|---|
| 2025年 48.0億ドル → 2026年 53.9億ドル → 2031年 102.6億ドル、年平均成長率 13.72%（2026〜2031） | 服薬アドヒアランスの世界市場。専用ソフト、接続センサー、スマート包装、関連サービスを含み、薬局の自動化機器は含まない | https://www.mordorintelligence.com/industry-reports/medication-adherence |
| 2025年 54.5億ドル、2026年 60.8億ドル → 2035年 153.5億ドル、年平均成長率 10.92%（2026〜2035） | 服薬アドヒアランスの世界市場。スマート吸入器、スマートピル、ディスペンサー、スマートボトルなどのハード製品とソフトを含む | https://www.rootsanalysis.com/reports/medication-adherence-market.html |


- 2社の数字は 2026 年で 53.9 億〜60.8 億ドル、成長率は 11〜14% と開きがある。市場の範囲がハード中心かどうかで違う。
- 顧客の課題を示すデータ: 米国の成人うつ病患者のうち、42.4% が抗うつ薬を最初の30日で中止し、90日を超えて続けたのは 27.6% だけだった（古い全国データ）。https://ajp.psychiatryonline.org/doi/abs/10.1176/appi.ajp.163.1.101
- この研究がそのまま取れる市場（SAM）: 抗うつ薬（とくに SSRI・SNRI）を使う **精神科の治験** での在宅の服薬確認と、同じ治験の睡眠評価のおまけとしての提供。臨床での見守りは精度と前向き検証が足りず、今はまだ取れない。上の世界市場の中でも、非接触センサーで抗うつ薬に絞った部分はごく一部で、数字にはしない。

## 3. 競合と実装例
- **Emerald Innovations**（研究者本人の会社）: 電波センサー「Invisibles」を製薬企業、バイオテック、研究財団の治験向けに提供している（2023年の Aspen Neuroscience との提携など）。https://www.biospace.com/article/releases/aspen-neuroscience-to-partner-with-rune-labs-and-emerald-innovations-to-incorporate-both-active-and-passive-digital-health-monitoring-in-trial-ready-cohort-screening-study/
  この研究の成果を一番取り込みやすいのはこの会社で、第三者が同じ研究で差をつけるのは難しい。
- **AiCure**: スマホのカメラ映像と音声から服薬を確認する AI。治験と医療機関向けで、25か国以上に顧客がいる。2019年にシリーズCで 2,450 万ドルを調達し、累計は約 5,200 万ドル。https://www.mobihealthnews.com/news/aicures-adherence-behavior-tracker-clinical-trials-therapy-collects-245m
  この研究との違い: 患者の操作が要らない受け身の測定だという点。ただし AiCure は服薬の場面そのものを見るのに対し、この研究は夜単位で約84%の確率的な推定にとどまる。
- **Proteus Digital Health / Abilify MyCite（大塚製薬）**: 錠剤に入れたセンサーで服薬を記録する方式。Proteus は 5 億ドル超を調達し、評価額は 15 億ドルだったが、2020年6月に破産法11条を申請した。医師の採用が限られ、実臨床でのエビデンスが乏しかったことが要因に挙げられている。https://www.mobihealthnews.com/news/digital-pill-maker-proteus-digital-health-files-bankruptcy
  精神科の服薬モニタリングに大きなお金をかけても売れにくかった前例として重い。
- **Sleepiz One+**: ドップラーレーダーを使う非接触のベッドサイド機器で、心拍と呼吸数について FDA の Class II 510(k) を取得した（2023年10月）。https://aasm.org/sleepiz-one-bedside-monitoring-device-receives-fda-clearance/
  センサー側はすでに一般化しつつあり、ハードでの差別化は難しい。差は「服薬を推定するモデル」だけになり、そのモデルの権利は研究者側にある。

## 4. ビジネスモデル
1. 治験向けのデジタルバイオマーカー（試験ごとの契約＋被験者1人あたりの料金）: Emerald や AiCure の形。払うのは製薬企業か CRO で、費用は治験予算から出る。センサーの貸し出し、設置、データ解析をまとめて請け負う。粗利は解析の部分で出るが、設置と回収の物流コストが大きい。立ち上げは、研究との共同研究 → 1試験での検証 → 複数の試験への展開、の順。
2. 製薬企業と組んだ服薬支援プログラム（Abilify MyCite 型）: 薬に付けて提供する。前例が商業的に失敗しているので参考にとどめる。https://www.mobihealthnews.com/news/digital-pill-maker-proteus-digital-health-files-bankruptcy
3. 医療機器としての在宅モニタリング（機器販売＋月額）: Sleepiz の形。保険の償還が取れることが前提になる。https://aasm.org/sleepiz-one-bedside-monitoring-device-receives-fda-clearance/

## 5. 提供の形
- 治験の被験者宅に置く据え置きの電波センサー＋クラウドの解析画面。治験の担当者（CRA）が、服薬していない可能性のある被験者を週ごとに確認する。
- 精神科クリニック・オンライン診療向けの補助ダッシュボード。本人の同意を得たうえで、医師・薬剤師が服薬の相談をするきっかけとして使う。前向き検証が済んでからの話。
- 既存の睡眠計測機器（レーダー型の見守り機器など）向けのモデルのライセンス（API／組み込み）。

## 6. 技術スタック
- センサー: FMCW や UWB、ドップラーのレーダー（家庭用の無線機器）。国内では技適（電波法の認証）を取った機器が必要。
- 信号処理: 呼吸波形の抽出、睡眠段階の推定。
- モデル: 時系列の深層学習（呼吸から薬の暴露を推定するエンコーダ）。学習には大規模な睡眠データ（PSG とレーダーの組み合わせ）と、正しい服薬の正解ラベルが要る。
- クラウド: 医療情報のガイドラインに沿ったクラウド（AWS/GCP/Azure の医療向け構成）、治験用の監査証跡（21 CFR Part 11 対応の EDC 連携）。
- 運用: 機器の配送と設置、遠隔保守。

## 7. 規模の分類: large
専用の電波センサー、大規模な睡眠データと正解ラベル、前向き臨床試験、医療機器（SaMD）としての承認、治験規制への対応のすべてが要り、数千万円規模の MVP では成り立たない。モデルの権利も研究者側の会社が持っている可能性が高い。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 抗うつ薬の早期中止が多い（30日で42.4%）。治験では服薬しない被験者がいると効果の測定が薄まる | https://ajp.psychiatryonline.org/doi/abs/10.1176/appi.ajp.163.1.101 |
| 市場規模と成長 | ○ | 服薬アドヒアランス市場は 2026 年に 53.9 億〜60.8 億ドル、年 11〜14% で伸びる（2社） | https://www.mordorintelligence.com/industry-reports/medication-adherence |
| 競合と差別化 | × | 研究者本人の会社 Emerald が同じセンサーで治験市場にいる。第三者がこの研究で差をつける余地が確かめられない | https://www.biospace.com/article/releases/aspen-neuroscience-to-partner-with-rune-labs-and-emerald-innovations-to-incorporate-both-active-and-passive-digital-health-monitoring-in-trial-ready-cohort-screening-study/ |
| 技術の成熟度（TRL） | × | TRL 3〜4 の目安。後ろ向きの研究で服薬は自己申告。外部の専門家も「実臨床での利用には準備ができていない」と述べている | https://news.mit.edu/2026/ai-sensor-can-tell-when-someone-takes-an-antidepressant-1209 |
| 必要な資金と期間 | × | 前向き試験、機器の量産、承認申請で数年・数十億円規模と見込まれる（推定で、出典のある数字はない） | |
| 規制・法務 | △ | 治験でのデジタルヘルス技術の使い方は FDA の最終ガイダンス（2023年12月）がある。診療で使うなら医療機器（SaMD）の承認、要配慮個人情報（服薬・精神疾患）の扱い、電波法の技適が要る | https://www.fda.gov/regulatory-information/search-fda-guidance-documents/digital-health-technologies-remote-data-acquisition-clinical-investigations |
| 知財とライセンス | × | 権利は MIT と Emerald 側にあるとみられる。論文のコードとモデルを商用で使える条件は確かめられなかった | https://dspace.mit.edu/handle/1721.1/164027 |
| 販売チャネル | △ | 製薬企業や CRO への直販は可能だが、AiCure や Emerald がすでに関係を作っている | https://www.mobihealthnews.com/news/aicures-adherence-behavior-tracker-clinical-trials-therapy-collects-245m |
| 収益性（単価・継続性） | △ | 治験は試験ごとの契約で、継続は治験の数次第。臨床向けは前例の Proteus が破綻している | https://www.mobihealthnews.com/news/digital-pill-maker-proteus-digital-health-files-bankruptcy |
| 主なリスクと打ち手 | △ | 監視されているように感じられる倫理面のリスクが大きく、夜単位で約84%という確率的な推定は誤判定が出る。打ち手は、同意を前提にした補助信号としての位置づけと、治験に限ること | https://news.mit.edu/2026/ai-sensor-can-tell-when-someone-takes-an-antidepressant-1209 |

**結論**: × が4つある（差別化、成熟度、資金、知財）ので no-go。課題と市場は確かにあるが、この研究を事業にできる立場にいるのは研究者側の Emerald Innovations で、第三者が入る余地は出典で確かめられなかった。残る道は、Emerald と組んで日本の治験に導入する代理店型の提携くらいだが、Emerald が日本でどう展開しているかは確かめられていない。
