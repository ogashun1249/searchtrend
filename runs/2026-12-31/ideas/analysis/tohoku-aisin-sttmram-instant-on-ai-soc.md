# STT-MRAM を載せた瞬時起動の AI SoC（東北大学・アイシン）

判定: **no-go**（規模: large）

電源投入から65.7msでOSが起動する実チップの成果は確かだが、比較対象は起動に約2.5秒かかる外付けメモリの構成である。市販品には100ms起動のカメラ用SoCや1推論9.4mJのマイコンがあり、16nm・MRAM・NPUを組み合わせた車載マイコンも発表済みだ。既存品では足りない顧客を出典で示せず、開発費も数千万ドル規模の目安になるため no-go とする。

## 1. 研究の中身

- 32MB の組込み STT-MRAM（電源を切っても消えない磁気メモリ）を載せた 16nm の AI SoC。AI の重みと OS の起動データをチップ内に置き、起動時の外部メモリからの転送を省く（https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv_press20261102_web03_emram.pdf）。
- チップは TSMC 16nm、Cortex-A53 デュアルコア、Mali-G31、AI アクセラレータを持つ。MRAM の内訳は重み用 20MB と内部メモリ 12MB（同資料の図1）。
- 同じ構成の実証チップは 2025年7月に発表済みで、起動時間 65.7ms も同じ値（https://www.nedo.go.jp/news/press/AA5_101864.html）。2026年11月の発表は学会発表に合わせたもので、起動の速さ自体は新しい結果ではない。
- 「16nm で MRAM」も初めてではない。NXP は 2025年3月に、車載で初の 16nm FinFET・MRAM 内蔵マイコンを発表している（https://www.nxp.com/company/about-nxp/newsroom/NW-NEW-S32K5-MICROCONTROLLER）。「世界初」は AI SoC としての主張と読む。
- 論文本体は開けていない。特許の範囲、第三者へのライセンス、設計データの公開は確認できなかった。

### 評価実験の中身

**電源投入から最初の物体検出までの時間（評価ボードでの比較、2026年11月発表）**

- 問題: 電源を入れてからカーネルが起動するまでの時間と、Tiny YOLOv3 で物体の種類と位置を答えるAI処理の時間を測る。
- 比べた条件: 従来方式は、電源投入後にDRAMを初期化し、SSDからU-BootとAIモデル（重み12MB）をDRAMへ転送する。新方式は、OSの起動データと重みを内蔵STT-MRAMに置いて直接読む。カーネル起動は2,535.3msと65.7ms、AI処理は594.6msと58.5ms。重みは8/16ビット混在で17.7MBから9.36MBに減らし、mAPは0.325から0.316。従来方式のチップ・OS・演算器が新方式と同じかは発表に書かれていない。
- 原文: 「従来方式では電源投入からカーネル起動まで 2,535.3 ミリ秒を要していたのに対し、今回の方式では 65.7 ミリ秒まで短縮されました」（https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv_press20261102_web03_emram.pdf）
- 用途との一致: partial。普段は電源を切り必要な時に起動して検出する用途に近いが、カメラの初期化・露光を含む時間か、車載の温度条件や電源の入切の繰り返しでどうなるかは示されていない。

**電源投入から最初のAI処理完了までのエネルギー（NEDOの実証システム、2025年7月発表）**

- 問題: 電源ONからOS起動を経て最初のAI処理が終わるまでの消費エネルギーを測る。
- 比べた条件: 従来技術は起動用メモリとメインメモリ（DRAM）をチップの外に付けた構成、開発技術はMRAMを内蔵した実証チップ。4.7624Jと0.0942J。コンパクトOSも同時に開発しており、MRAMだけの効果を分けた測定は示されていない。
- 原文: 「従来技術4.7624Jに対し開発技術は0.0942Jと50倍以上の改善効果を確認しました」（https://www.nedo.go.jp/news/press/AA5_101864.html）
- 用途との一致: partial。1回の起動と検出だけの測定で、1日の起動回数や待機、通信を含む機器全体の電池寿命は測っていない。

**数字を使う時の注意**

- 「1/50」の比較対象に食い違いがある。2025年の発表では、電源投入から最初の AI 処理完了までのエネルギー（4.7624J と 0.0942J、約50.6倍）を指す（https://www.nedo.go.jp/news/press/AA5_101864.html）。2026年の発表は、1フレームの推論 50.7mJ を「従来比1/50」と書く（https://www.tohoku.ac.jp/japanese/2026/11/press20261102-03-emram.html）が、対応する従来の1フレームの値は載っていない。50.7mJ と 4.7624J を組み合わせて比べてはいけない。
- 全体の 25.2 倍は、起動と AI 処理の合計（3,129.9ms と 124.2ms）から計算でき、発表と合う。
- 効果のすべてを MRAM のおかげとは言えない。コンパクト OS の開発や重みの削減も同時に行っていて、個別の効果は示されていない。
- mAP を測ったデータセットと入力解像度は、発表資料に書かれていない。

## 2. 市場

- 2025年 約3億ドルから2031年 40億ドル超。うちMRAMは2031年に約11億ドル。範囲: 組込み新型不揮発メモリ（RRAM・MRAM・PCM）の世界市場。AI SoCの市場ではない（Yole、2026年版）（https://www.yolegroup.com/product/report/emerging-non-volatile-memory-2026/）
- 2023年 3,200万ドルから2029年 26億ドル、年平均成長率109%。範囲: 同じ区分の旧版の予測（Yole、2024年版）（https://www.storagenewsletter.com/?p=277787）
- 2025年 27億ドルから2032年 82億ドル、年平均成長率17%。出荷は1億5,500万個から4億600万個。範囲: 産業・企業向けエッジAIチップセット（IoT Analytics、2026年12月）（https://iot-analytics.com/edge-ai-chipset-market/）
- 2025年 36.7億ドルから2031年 115.4億ドル、年平均成長率21.05%（2026〜2031年）。範囲: エッジAIチップ全体、消費者向け機器を含む（Mordor Intelligence）（https://www.mordorintelligence.com/industry-reports/edge-artificia-intelligence-chips-market）
- 2025年 261.4億ドルから2030年 589.0億ドル、年平均成長率17.6%。範囲: エッジAIハードウェア。スマートフォン用CPUなどを含む広い範囲（MarketsandMarkets）（https://www.marketsandmarkets.com/Market-Reports/edge-ai-hardware-market-158498281.html）

調査会社ごとに範囲が違うため、数字を足したり直接比べたりはできない。官公庁統計で、この用途に当たる区分は見つけていない。

研究が取れる市場（SAM）は、次の3つをすべて満たす機器に絞られる。普段は電源を完全に切りたい、起動直後に画像認識が要る、モデルが約20MB以下に収まる。この範囲の金額を示す出典はなく、推計もしない。

## 3. 競合と実装例

- **NXP S32K5**: 16nm FinFET・MRAM・NPUを組み合わせた車載マイコンで、2025年第3四半期に主要顧客へサンプル出荷予定と発表済み。研究の違いは、Cortex-A53とGPUを持ち、32MBのMRAMに画像検出の重みとOSを置く点（https://www.nxp.com/company/about-nxp/newsroom/NW-NEW-S32K5-MICROCONTROLLER）
- **Renesas RA8P1**: MRAM 1MBとNPU（256GOPS）を持つマイコン。大きいモデルは外付けメモリを使うため、9.36MBの重みを内蔵できる点が研究の違い（https://www.renesas.com/en/about/newsroom/renesas-sets-new-mcu-performance-bar-1-ghz-ra8p1-devices-ai-acceleration）
- **STMicroelectronics STM32N6**: YOLOv8n（256×256）を1推論9.4mJ・約29msで動かし、量産向けに提供中。内蔵フラッシュを持たないので、重みを内蔵して電源断から起動できる点が研究の違い。1推論の電力で研究が優れるという根拠はない（https://ultralytics.com/customers/embedded-vision-ai-with-ultralytics-yolo-and-stmicroelectronics-mcu）
- **OmniVision OA805**: 電源を完全に切った状態から100msで起動する電池カメラ向けSoCを2020年に発表。研究の違いはOS起動後にAIの重みの転送も要らない点（https://www.cnx-software.com/2020/01/08/omnivision-oa805-4k-video-camera-soc-supports-100-ms-boot-time-4k-hevc-encoding/）
- **Rockchip RV1126**: 2.0TOPSのNPUを持つカメラ向けSoCで、公称250msの高速起動（同じ記事のコメント欄に、起動ログでは約3秒だったという指摘あり）。研究は実測65.7ms（https://cnx-software.com/2021/01/22/rockchip-rv1126-ai-camera-soc-features-2-0-tops-npu-promises-250ms-fast-boot）

S32K5 のサンプル出荷予定は https://www.eejournal.com/industry_news/new-s32k5-microcontroller-family-advances-zonal-sdv-architectures-and-extends-the-nxp-coreride-platform/ でも確認した。STM32N6 は大量供給できる段階にある（https://newsroom.st.com/media-center/press-item.html/p4665.html）。

STM32N6 の 9.4mJ と研究の 50.7mJ は、モデル・解像度・測定範囲が違うので優劣は決められない。それでも「既存品より1推論が省電力」とは言えない。

残る違いは、約10MBの重みと OS をまとめて内蔵し、電源断から約0.12秒で最初の検出を終える点にある。これがないと困る顧客を探したが、第三者の出典は見つからなかった。既存品があるからではなく、参入の余地を具体的に示せないため × とする。

## 4. ビジネスモデル

- **カスタム SoC の設計受託**: 機器メーカーが開発費（NRE）と量産チップの代金を払う。ソシオネクストは NRE 売上と製品売上を分けて開示している（https://eetimes.itmedia.co.jp/ee/articles/2508/01/news053_2.html）。
- **汎用チップと評価ボードの販売**: STM32N6 の評価ボードは 185 ドルと 56.25 ドル（https://www.cnx-software.com/2024/12/13/stmicro-releases-stm32n6-cortex-m55-mcu-series-with-in-house-npu-and-dedicated-computer-vision-pipeline/）。安いボードで開発者を集め、量産チップで稼ぐ形。
- **設計・試作サービス**: 東北大学は AI アクセラレータと MRAM の設計・試作サービスを検討している（https://www.nedo.go.jp/media/focusnedo/20261112_spin.html）。

始めるなら、評価ボードの貸し出し、1社との共同開発、量産の順になる。チップの単価と原価は公表されておらず、粗利は見積もれない。

## 5. 提供の形

- 車載部品メーカー向けの組み込みチップ（駐車中は電源を切り、乗員が近づいた時に起動して周囲を認識する装置）
- 電池駆動カメラのメーカー向けのカメラモジュール（人感センサーで電源を入れ、1回だけ検出してまた切る）
- 設備点検機器のメーカー向けの評価ボードと、既存モデルをMRAMに収める変換ツール

いずれも用途の仮説で、顧客への聞き取りはしていない。

## 6. 技術スタック

- TSMC 16nm FinFET（MRAM混載）
- Arm Cortex-A53 デュアルコア、Mali-G31、AIアクセラレータ、STT-MRAM 32MB（重み20MB＋内部メモリ12MB）、SRAM
- 8/16ビット混在の量子化と重み共有、Tiny YOLOv3相当の小型検出モデル
- チップ内に収まるコンパクトOSとブートローダー
- 高位合成（C言語の動作モデルからRTL）
- カメラ、人感センサーなどの起動信号、電源制御回路

## 7. 規模の分類

`large`。専用チップの設計と 16nm の製造委託が前提になる。16/14nm 世代の SoC 開発費は、既存 IP を使っても一般に 2,000万〜5,000万ドルという 2014年の記事がある（https://semiengineering.com/how-much-will-that-chip-cost）。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 車載の暗電流とOSの起動時間は、発表元が課題として挙げている。ただし、65.7msでなければ困る顧客を示す第三者の出典は見つからなかった。米国の後方カメラの基準は後退開始から2.0秒以内の表示で、65.7msは求めていない | https://www.law.cornell.edu/cfr/text/49/571.111 |
| 市場規模と成長 | ○ | 産業・企業向けエッジAIチップセットは2025年27億ドルから2032年82億ドルの予測。ただし瞬時起動の市場だけを切り出した数字はない | https://iot-analytics.com/edge-ai-chipset-market/ |
| 競合と差別化 | × | 瞬時起動は100msのカメラ用SoCが2020年に、16nm・MRAM・NPUの組み合わせは車載マイコンが2025年に発表済み。研究だけの強み（約10MBの重みも内蔵）がないと困る顧客と用途を、出典で示せない | https://www.cnx-software.com/2020/01/08/omnivision-oa805-4k-video-camera-soc-supports-100-ms-boot-time-4k-hevc-encoding/ |
| 技術の成熟度 | △ | 実チップと評価ボードで動作を確認しており、TRLは5〜6程度と見る（筆者の推定）。車載の認定や量産時の歩留まりは公表されていない | https://www.nedo.go.jp/news/press/AA5_101864.html |
| 必要な資金と期間 | × | 16/14nm世代のSoC開発費は、既存IPを使っても一般に2,000万〜5,000万ドルとされる（2014年の記事）。最新の金額と量産までの期間は確かめられなかった | https://semiengineering.com/how-much-will-that-chip-cost |
| 規制・法務 | △ | 車載では機能安全への対応が要る（競合のS32K5はASIL-Dまでをうたう）。16/14nm以下のロジックICは米国の輸出規則で推定規制の対象になり得るため、個別の確認が必要。カメラ画像を扱うなら個人情報への配慮も要る | https://www.afslaw.com/perspectives/alerts/bis-implements-additional-due-diligence-measures-front-end-fabricators-and |
| 知財とライセンス | △ | アイシンと東北大学の共同成果で、特許の範囲と第三者への提供条件は公表資料で確認できない。Arm、TSMCのMRAMなど第三者の技術も必要 | https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv_press20261102_web03_emram.pdf |
| 販売チャネル | △ | アイシンには車載機器への応用という自社の出口がある。外部の新規参入者は、車載・カメラメーカーの採用をゼロから取る必要がある | https://www.nedo.go.jp/news/press/AA5_101864.html |
| 収益性（単価・継続性） | △ | 設計受託なら開発費と量産品の売上が見込めるが、このチップの単価・原価・歩留まりは非公表。32MBのMRAMを載せる費用が、外付けメモリを省く分に見合うかは不明 | https://eetimes.itmedia.co.jp/ee/articles/2508/01/news053_2.html |
| 主なリスクと打ち手 | △ | 主なリスクは、既存チップで足りること、対応モデルが限られること、比較対象の条件が不明なこと。開発の前に、市販チップで同じ用途を測り、差が残るかを確かめる | https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv_press20261102_web03_emram.pdf |

### 判定を見直す条件

- 市販の高速起動チップでは足りないと言う顧客が、必要な起動時間と電池寿命を数字で示す。
- アイシンか東北大学が、評価ボードや設計データの外部提供と利用条件を公表する。
- 論文で、比較対象の条件と、カメラの初期化を含む時間が確認できる。

### 確かめられなかったこと

- 論文本体、従来方式の詳しい条件、mAP のデータセット。
- 特許とライセンス条件、量産の計画、チップの単価。
- 最新の 16nm 開発費と、車載の認定にかかる期間。

## 出典

- https://www.tohoku.ac.jp/japanese/2026/11/press20261102-03-emram.html
- https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv_press20261102_web03_emram.pdf
- https://www.nedo.go.jp/news/press/AA5_101864.html
- https://www.nedo.go.jp/media/focusnedo/20261112_spin.html
- https://www.nxp.com/company/about-nxp/newsroom/NW-NEW-S32K5-MICROCONTROLLER
- https://www.eejournal.com/industry_news/new-s32k5-microcontroller-family-advances-zonal-sdv-architectures-and-extends-the-nxp-coreride-platform/
- https://www.renesas.com/en/about/newsroom/renesas-sets-new-mcu-performance-bar-1-ghz-ra8p1-devices-ai-acceleration
- https://www.cnx-software.com/2020/01/08/omnivision-oa805-4k-video-camera-soc-supports-100-ms-boot-time-4k-hevc-encoding/
- https://cnx-software.com/2021/01/22/rockchip-rv1126-ai-camera-soc-features-2-0-tops-npu-promises-250ms-fast-boot
- https://ultralytics.com/customers/embedded-vision-ai-with-ultralytics-yolo-and-stmicroelectronics-mcu
- https://newsroom.st.com/media-center/press-item.html/p4665.html
- https://www.cnx-software.com/2024/12/13/stmicro-releases-stm32n6-cortex-m55-mcu-series-with-in-house-npu-and-dedicated-computer-vision-pipeline/
- https://www.yolegroup.com/product/report/emerging-non-volatile-memory-2026/
- https://www.storagenewsletter.com/?p=277787
- https://iot-analytics.com/edge-ai-chipset-market/
- https://www.mordorintelligence.com/industry-reports/edge-artificia-intelligence-chips-market
- https://www.marketsandmarkets.com/Market-Reports/edge-ai-hardware-market-158498281.html
- https://semiengineering.com/how-much-will-that-chip-cost
- https://www.law.cornell.edu/cfr/text/49/571.111
- https://www.afslaw.com/perspectives/alerts/bis-implements-additional-due-diligence-measures-front-end-fabricators-and
- https://eetimes.itmedia.co.jp/ee/articles/2508/01/news053_2.html
