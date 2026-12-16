# pet-textile-to-polyamide-diamine-ecoli: 廃ポリエステルから改変大腸菌でポリアミド原料ジアミンを作る

判定: **no-go** / 規模: **large**

要点を先に書く。技術そのものは本物だが、(1) 作る分子（p-キシリレンジアミン）の世界市場が
年 3 億ドル未満と小さく、(2) 実験は 10 mL・mM スケールの休止菌体カスケードで TRL は 3〜4 相当、
(3) 同種の発酵プラントは 1 系列で 100 億円規模の投資が要る（後述の実例）。
「小さい市場に大きな設備」という組み合わせなので、現時点では事業化の余地が出典で確かめられない。

---

## 1. 研究の中身

- 論文: Dickey, Selvam, Andini, Nain, Vlachos, Kunjapur
  "Robust cellular transformations of PET deconstruction products by import of glycol esters",
  *Science Advances* (2026), DOI 10.1126/sciadv.aee5415。
  DOE Office of Science のハイライト: https://www.energy.gov/science/ber/articles/repurposing-plastic-waste-engineered-bacteria-make-industrial-precursors
- 新しい点: PET の分解物である MHET・BHET（グリコールエステル）を、専用のトランスポーターを入れずに
  大腸菌が取り込めること。酸化還元酵素遺伝子を 22 個欠失させた株 ROAR.Δ22 が、中間体の分解を止める。
  これにより PET 由来の芳香環を p-キシリレンジアミン（pXYL、ポリアミド・エポキシ硬化剤用の芳香族ジアミン）
  へ変換する。出典: 同上 DOE ハイライト。
- 実証された数値（プレプリント本文 https://www.biorxiv.org/content/10.1101/2025.10.01.679844.full.pdf ）:
  - 5 mM MHET から pXYL 収率 93.1%、5 mM BHET から 95.9%（複数菌体の組み合わせ）。
  - TPA からは pH 5.2 で 97% 変換、pH 7.5 では変換ゼロ（取り込みが pH 依存）。
  - 基質濃度 10/20/40 mM でも中間体 TPAL が 4 時間で 77〜83%、8 時間で 40 mM から 84〜89%。
  - 実廃棄物: 赤いポリエステル T シャツのグリコール分解物（BHET 78%、MHET 21%）から pXYL 89.5%、
    PET ボトル由来（BHET 99%）から 90.5%。DOE が言う「80% 超」はこの全体収率。
  - 反応スケールは 300 µL から **10 mL** へ拡大したところまで。g/L 単位の力価（titer）は本文に示されていない。
    一部の図は n=1。
- ライセンス・特許: DOE の Center for Plastics Innovation（EFRC）と DOE Early Career の支援。
  大学発明なので Bayh-Dole により大学（University of Delaware）が権利を持ち DOE が march-in 権を持つ建て付けになるが、
  **本ルートの特許出願番号も、UD の実施許諾条件も、今回の調査では確認できなかった**（検索で出てきたのは
  研究ページと学位論文 https://udspace.udel.edu/items/60edf897-3e99-4e0b-bec0-ab70f44cc740 のみ）。
  プレプリントにライセンス表記は見当たらず、菌株の利用には MTA が必要と考えるのが自然。

## 2. 市場

| 数字 | 範囲（どの市場か） | 出典 |
|---|---|---|
| 2.87 億ドル（2025）→ 5.21 億ドル（2033）、CAGR 7.6% | p-キシリレンジアミン（この研究が作る分子そのもの）の世界市場 | https://datahorizzonresearch.com/p-xylylenediamine-market-43216 |
| 約 6.5 億ドル（2024）→ 約 11 億ドル（2033）、CAGR 5.8% | メタ体（MXDA、ナイロン MXD6 とエポキシ硬化剤用）の世界市場 | https://datahorizzonresearch.com/meta-xylylene-diamine-market-66467 |
| 435.7 億ドル（2025）→ 641.1 億ドル（2033）、CAGR 4.7% | ポリアミド全体（PA6/PA66/バイオ系/特殊品、繊維＋エンプラ） | https://www.grandviewresearch.com/industry-analysis/polyamide-market |
| 194 億ドル（2025）→ 374.6 億ドル（2033）、CAGR 8.1% | 再生 PET（rPET、繊維・シート・ボトル等） | https://www.grandviewresearch.com/industry-analysis/recycled-polyethylene-terephthalate-pet-market |
| 国内供給 82 万 t に対し、約 50 万 t が焼却等で処分。家庭からの 79.6 万 t のうちリサイクルは約 7% | 日本の繊維製品のマテリアルフロー（2025 年版、一部は FY2023 実績） | https://www.env.go.jp/policy/sustainable_fashion/goodpractice/materialflow_reiwa7.pdf |

SAM の絞り込み（言葉で）: ポリアミド 435 億ドルはそのままでは取れない。ナイロン MXD6 に使われるのは
**メタ体**で、この研究が作るのは**パラ体**なので、MXD6 市場も直接は置き換えられない。
現実の SAM は「p-キシリレンジアミンを使うポリウレア塗料・エポキシ硬化剤・特殊ポリアミド」であり、
世界で年 3 億ドル規模（上表、ただし出典は信頼度の低い単一の調査会社 1 社のみで、官公庁統計や
IDC/Gartner/富士経済クラスの裏取りはできなかった）。rPET 市場 194 億ドルは「原料の出口の代替案」であって
この製品の市場ではない。

## 3. 競合と実装例

| 企業 | 何をしているか | 資金・形態 | 出典 |
|---|---|---|---|
| Carbios（仏） | 酵素による PET 解重合、Longlaville 工場。建設費 約 2.3 億ユーロ、確定公的資金 4,250 万ユーロ、ファイナンス完了目標 2026 Q3、生産開始目標 2028 H1 | 上場・プラント型 | https://www.carbios.com/en/supported-by-significant-progress-in-the-financing-of-its-industrial-project-in-france-carbios-confirms-its-objective-to-build-the-longlaville-plant/ |
| Samsara Eco（豪） | 酵素でナイロン 6,6・ポリエステル・混紡を「元の分子」に戻す。2024 年に 6,500 万ドル調達、累計 1 億 500 万ドル。Lululemon・日立ベンチャーズ等が出資 | VC＋自社プラント | https://techcrunch.com/2024/06/26/temasek-main-sequence-back-enzymatic-recycling-tech-startup-samsara-eco-in-65m |
| 三菱ガス化学ほか | MXDA の既存大手（MXDA 市場の主要プレイヤーとして記載） | 既存石化プラント | https://datahorizzonresearch.com/meta-xylylene-diamine-market-66467 |
| p-XDA の既存供給者 | Huntsman, BASF, Dow, Solvay, Evonik 等が供給者として列挙 | 既存石化 | https://datahorizzonresearch.com/p-xylylenediamine-market-43216 |

この研究の差別化（言えること）: 競合は「PET → PET」「ナイロン → ナイロン」の**同一ポリマーへの戻し**であり、
色物・混紡で値が付かない低品位原料ほど不利になる。本研究は色付き T シャツの分解物からでも pXYL を 89.5% 得ており、
**低品位フィードを別分子（より高単価の芳香族ジアミン）へ横展開**する点が違う。
差別化（言えないこと）: 既存の石化ルート（p-キシレン → テレフタロニトリル → 水素化）に対する
**コスト優位は一切示されていない**。単価も収率あたりの製造原価も出典がない。石化品より高いなら、
環境価値プレミアムを払う顧客を特定するしかないが、pXDA の用途（塗料・エポキシ硬化剤）は
衣料や食品容器のようなブランド主導のプレミアムが効きにくい B2B 中間材である。

## 4. ビジネスモデル（参考実例）

1. **技術ライセンス＋プロセス提供（Genomatica 型）**: Novamont が Genomatica の GENO BDO プロセスで
   年 3 万 t のバイオ 1,4-BDO 工場を 1 億ユーロで建設・2016 年稼働。
   払うのは川下の化学メーカー、ライセンス料＋ロイヤリティ、粗利は高いが案件数が少なく立ち上がりが遅い。
   https://www.synbiobeta.com/read/novamont-opens-worlds-first-commercial-plant-for-bio-based-intermediate-chemical
2. **自社プラント＋オフテイク事前契約（Carbios 型）**: 建設前に能力の 70% 分の先売り契約を積む。
   払うのはブランド・コンバーター、長期供給契約、粗利は原料（廃棄物）の仕入れ価格に強く依存。
   https://www.carbios.com/en/supported-by-significant-progress-in-the-financing-of-its-industrial-project-in-france-carbios-confirms-its-objective-to-build-the-longlaville-plant/
3. **戦略投資家との共同開発（Samsara Eco 型）**: 顧客（Lululemon 等）が出資者を兼ね、
   開発費を実質的に分担する。累計 1 億 500 万ドル。
   https://techcrunch.com/2024/06/26/temasek-main-sequence-back-enzymatic-recycling-tech-startup-samsara-eco-in-65m

立ち上げの順番として現実的なのは 3 → 1（受託研究・共同開発で 2〜4 年、その後プロセスライセンス）。
最初から 2（自社プラント）は、SAM 3 億ドルに対して 100 億円級の設備を建てることになり合わない。

## 5. 提供の形

1. **プロセスライセンス＋菌株供給**: 既存の化学リサイクル事業者（解重合設備を持つ）に、
   グリコール分解後の BHET/MHET を pXYL に変える工程をライセンス。使う人は化学プラントのプロセス技術者。
2. **特殊品の受託生産（少量・高単価）**: 研究用・評価用の「廃棄物由来 pXDA」を kg〜t 単位で塗料・
   エポキシメーカーの材料開発部門に売る。使う場面は顧客の配合評価と環境訴求製品の試作。
3. **（将来）自社プラント**: 1 の実績が出てから。現時点では非現実的。

## 6. 技術スタック

- 生物: 大腸菌 ROAR.Δ22（酸化還元酵素 22 遺伝子欠失）、カルボン酸還元酵素・トランスアミナーゼ系の多段カスケード、
  休止菌体（resting cell）反応、複数株の組み合わせ運用。
- 化学: PET のグリコール分解（glycolysis）設備、生成物（BHET/MHET）の前処理・pH 制御。
- 下流: ジアミンの分離精製（抽出・蒸留）、水系廃液処理。← 論文に記載がなく、ここが最大の未知。
- 設備: 発酵槽（数 m3〜）、菌体回収、GMO の封じ込め設備（contained use）。
- データ: 原料ロット（色・混紡比）ごとの分解物組成と収率の対応データ。

## 7. 規模の分類

**large**。グリコール分解設備＋発酵設備＋ジアミン精製という 3 工程の化学プラントが要る。
類似規模の実例では、バイオ BDO 年 3 万 t で 1 億ユーロ（Novamont/Genomatica）、
酵素 PET リサイクルで 2.3 億ユーロ（Carbios Longlaville）。数人・数千万円の MVP では到達できない。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 日本だけで年 50 万 t の繊維が焼却等で処分され、家庭由来のリサイクルは約 7%。処理に困っているのは事実だが、「pXDA が足りなくて困っている顧客」は確認できなかった。課題は原料側にあり、製品側の引きが弱い | https://www.env.go.jp/policy/sustainable_fashion/goodpractice/materialflow_reiwa7.pdf |
| 市場規模と成長 | × | 作る分子そのものの世界市場が 2.87 億ドル（2025）。しかも出典は信頼度の低い調査会社 1 社のみで裏取り不能。ポリアミド 435 億ドルはメタ体/PA6/PA66 が中心で、パラ体では直接取れない | https://datahorizzonresearch.com/p-xylylenediamine-market-43216 / https://www.grandviewresearch.com/industry-analysis/polyamide-market |
| 競合と差別化 | △ | 低品位フィードから別分子へ行く点は Carbios・Samsara と違う。ただし既存石化ルートに対するコスト優位は未提示 | https://www.carbios.com/en/supported-by-significant-progress-in-the-financing-of-its-industrial-project-in-france-carbios-confirms-its-objective-to-build-the-longlaville-plant/ |
| 技術の成熟度（TRL） | × | TRL 3〜4 相当。反応は 300 µL → 10 mL、基質は mM オーダー、複数株の休止菌体カスケード、g/L 力価の記載なし、一部の図は n=1。分離精製の実証もなし | https://www.biorxiv.org/content/10.1101/2025.10.01.679844.full.pdf |
| 必要な資金と期間 | × | 類似プラントで 1 億ユーロ（3 万 t、BDO）〜2.3 億ユーロ（Carbios）。Carbios は資金調達が 2026 Q3 目標、生産開始 2028 H1 と当初計画から後ろ倒し。市場 3 億ドルに対して重すぎる | https://www.synbiobeta.com/read/novamont-opens-worlds-first-commercial-plant-for-bio-based-intermediate-chemical / https://www.carbios.com/en/supported-by-significant-progress-in-the-financing-of-its-industrial-project-in-france-carbios-confirms-its-objective-to-build-the-longlaville-plant/ |
| 規制・法務 | △ | 遺伝子改変微生物の商用利用は米 TSCA の「intergeneric microorganism」として EPA の新規微生物審査（TSCA 5 条）の対象。日本国内生産ならカルタヘナ法の第二種使用等の確認が別途必要（本調査では一次出典未確認）。芳香族ジアミンそのものの労働安全・輸送規制も要確認 | https://www.epa.gov/regulation-biotechnology-under-tsca-and-fifra/tsca-biotechnology-regulations |
| 知財とライセンス | △ | DOE EFRC 資金（Bayh-Dole、DOE の march-in 権）。UD の特許出願・実施許諾条件は確認できず。菌株は MTA 前提と見るべき | https://www.energy.gov/science/ber/articles/repurposing-plastic-waste-engineered-bacteria-make-industrial-precursors |
| 販売チャネル | △ | B2B 化学中間体の既存流通に乗せる形。ただし供給側は Huntsman/BASF/Dow 等の大手が列挙されており、新規参入の棚は狭い | https://datahorizzonresearch.com/p-xylylenediamine-market-43216 |
| 収益性（単価・継続性） | × | pXDA のトン単価も石化ルートの製造原価も出典で確認できず、粗利が計算できない。小さな市場＋重い設備＋単価不明という三重の不確実性 | （確認できず） |
| 主なリスクと打ち手 | × | 最大リスクは「スケールアップで収率が落ちる」こと（10 mL → m3 で酸素移動・毒性・菌体コストが効く）。打ち手は連続培養化や酵素固定化だが、いずれも数年の研究が前提。市場が小さいため、成功しても回収原資が足りない | https://www.biorxiv.org/content/10.1101/2025.10.01.679844.full.pdf |

× が 4 項目（市場規模、技術成熟度、必要資金、収益性）あるため **no-go**。

### 見直すとしたらどんな条件か
- p-XDA のトン単価と石化ルートの原価が出典で取れ、バイオルートが同等以下になりうると示せたとき。
- 同じ菌株・同じ取り込み機構で、市場の大きい分子（例: PA66 用ジアミンなど）に展開できることが示されたとき。
  この研究の本質は「グリコールエステルの取り込み」なので、下流の酵素を替えれば別の分子に行ける可能性はあるが、
  今回の論文はそこまで示していない。
- 研究室側が数 L 以上の発酵で g/L 単位の力価を出したとき（TRL 5 相当）。

## 確かめられなかったこと
- p-キシリレンジアミンの実勢価格（トン単価）と既存石化ルートの製造原価。
- University of Delaware の特許出願番号と実施許諾の条件、菌株の MTA 条件。
- Science Advances 掲載版の本文（OSTI は robots.txt が読めず取得不可、プレプリントで代替した）。
- 日本のカルタヘナ法・第二種使用等の具体的な手続と期間（一次出典を当たれていない）。
- p-XDA / MXDA の市場規模は、いずれも信頼度の低い調査会社 1 社ずつしか取れておらず、2 社比較ができていない。
