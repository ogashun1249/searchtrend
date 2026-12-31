# 患者ごとに5分で調整する X線とCTの位置合わせAI（xvr）

**判定: no-go / 規模: large**

術前CTと術中X線の位置合わせは、Augmedics や Cydar などがすでに米国で認可を得て製品にしている。xvr は部位を限らず短時間で個別調整できる点が新しいが、市販品との比較がなく、既存のものでは足りない顧客と用途を出典で示せなかった。コードは誰でも使え、著者らも手術ロボット会社と協業中のため、後から入る側の優位を説明できない。

## 1. 研究の中身

手術中のX線画像は平面なので、器具が体の奥のどこにあるかが分かりにくい。xvr は、手術前に撮ったCTやMRIと手術中のX線を自動で重ね、X線がどの位置と角度から撮られたかを求める（https://news.mit.edu/2026/new-ai-technique-could-make-minimally-invasive-surgeries-safer-more-precise-0916）。

- 新しい点: 患者本人のCTから模擬のX線を大量に作り、その患者専用のモデルを作る。人が正解を付けたデータはいらない。2,245件のCT・MRIで先に学習した基盤モデルを使い、個別の学習を12時間から5分に縮めた（https://arxiv.org/html/2503.16309v2）。
- 掲載: Nature、2026年9月16日（https://www.nature.com/articles/s41586-026-11045-x）。本文は有料のため、中身は同名論文の arXiv 版 v2（2026年5月19日）で確かめた。
- 評価の規模: 公開データの21人（遺体を含む）と病院のデータの54人。著者自身が「まだ比較的少ない」とし、性能の優位は慎重に読むよう書いている（https://arxiv.org/html/2503.16309v2）。

### 評価実験の中身

**実験1: DeepFluoro（骨盤）。用途との一致は partial。**
- 問題: 遺体6体のCTと実際のX線362枚を使い、X線1枚から撮影装置の位置と向きを答える。
- 比べた条件: 最初の位置の決め方を変え、その後に画像の一致度で微調整した。誤差1mm未満になった割合は次のとおり（https://arxiv.org/html/2503.16309v2）。

| 最初の位置の決め方 | 1mm未満の割合 |
|---|---|
| 本人のCTで5分追加学習 | 40.9% |
| 本人のCTだけで12時間学習 | 41.4% |
| 個別の追加学習なしの基盤モデル | 31.2% |
| 固定の位置＋xvr の微調整 | 7.6% |
| 固定の位置＋従来ソフト xReg | 0.3% |
| 目印検出モデル＋従来ソフト xReg | 3.3% |

- 原文: "iterative optimization initialized with either our finetuned or de novo networks, achieving SMSRs of 40.9% and 41.4%, respectively"
- 読み方: 固定の位置から始めた2条件は、微調整のソフトだけが違う。目印検出＋xReg と xvr の差は、最初の位置と微調整の両方が違うため、どちらか一方の効果とは言えない。
- 用途との違い: 位置合わせという作業は同じだが、遺体の過去画像での評価で、生きた患者の手術中に使った結果でも、市販のナビ製品との比較でもない。

**実験2: Brigham and Women's Hospital の50人・122枚。用途との一致は partial。**
- 問題: CT血管撮影と術中の血管造影から、撮影装置の位置と向きを答える。正解は医師が付けた対応点から求めた。
- 比べた条件: 患者ごとの調整をしない頭部用モデルで始める場合と、画像ファイルに記録された装置の角度などから始める場合。誤差の中央値は1.2mmと180.3mmだった（https://arxiv.org/html/2503.16309v2）。
- 原文: "from neurosurgery patients at Brigham and Women’s Hospital without patient-specific adaptation"
- 用途との違い: 実患者の画像だが手術後にまとめて処理した評価で、患者ごとの5分調整は使っておらず、手術の結果が良くなるかも測っていない。この結果を「5分の個別調整の効果」の根拠にはできない。

**数字を読む時の注意**
- 5分調整したモデルが直接出す位置は、骨盤で中央値53.6mmずれている。数秒の微調整を足して初めて1.1mmになる（https://arxiv.org/html/2503.16309v2）。
- 微調整後の誤差は部位で違う。大腿骨は中央値8.0mm、脳血管は1.4mm、新生児4人は2.3mm（https://arxiv.org/html/2503.16309v2）。MIT の発表にある「サブミリの精度」（https://news.mit.edu/2026/new-ai-technique-could-make-minimally-invasive-surgeries-safer-more-precise-0916）は、すべての部位や画像に当てはまるわけではない。
- 論文の誤差はカメラを基準にした座標で計算されている。開発元は、世界座標での誤差のほうが一般的な考え方だとして、公開コードでは両方を出すようにした（https://raw.githubusercontent.com/eigenvivek/xvr/main/README.md）。他の製品の誤差とそのまま比べられない。

**ライセンス**
- コード（https://raw.githubusercontent.com/eigenvivek/xvr/main/LICENSE）と学習済みの重み（https://huggingface.co/eigenvivek/xvr）はMITライセンスで、商用利用を妨げない。
- 学習データのうち FDG-PET-CT-Lesions は、顔を消した版が CC BY 4.0、元の版は利用に審査が要る（https://www.cancerimagingarchive.net/collection/fdg-pet-ct-lesions/）。CTPelvic1K と TotalSegmentator の条件は、配布元を開けず確かめられなかった。
- xvr の特許出願は検索で見つからなかったが、無いことの証明ではない。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 2025年 14億ドル → 2035年 26億ドル（年6.5%成長） | 世界の手術ナビゲーション装置（GMInsights） | https://www.gminsights.com/industry-analysis/surgical-navigation-systems-market |
| 2025年 25.5億ドル → 2030年 39.1億ドル（年9.0%成長） | 世界の画像誘導ナビゲーション。ワークステーションとソフトを含む（MarketsandMarkets） | https://www.marketsandmarkets.com/Market-Reports/image-guided-navigation-market-129650813.html |
| 2026年 108.2億ドル、2027年 123.0億ドル → 2032年 232.9億ドル（年13.62%成長） | 世界の手術ナビゲーション装置（Mordor Intelligence） | https://www.mordorintelligence.com/industry-reports/surgical-navigation-systems-market |
| 2024年 2,260億円（国内生産金額） | 日本の医療用X線装置とX線管。接続先の装置の規模で、この事業の市場ではない（厚労省統計を薬事日報が報道） | https://www.yakuji.co.jp/entry133486.html |

手術ナビの市場は調査会社によって約14億ドルから約108億ドルまで開く（基準の年は2025年と2026年）。範囲の定義がそろっていないため、平均しても意味がない。

研究がそのまま取れる市場は「術前CTがあり、透視を使い、骨のような硬い部分を目印にできる手術で、専用ナビを持たない施設か、その施設に機器を売る会社」に限られる。この範囲の金額を示す出典は見つからなかった。

## 3. 競合と実装例

| 会社 | この研究との違い | 出典 |
|---|---|---|
| Augmedics（xvision Spine System） | 術前CTと術中2D X線の位置合わせが2024年10月に認可済み。背骨・骨盤用で専用ヘッドセットと一体。xvr は部位を限らない設計だが、精度の直接比較はない | https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241481.pdf |
| Cydar（Cydar EV Maps） | 術前CTの血管の地図を透視画像に重ねるクラウドソフト。血管の変形にも対応し、xvr（硬い部分だけ）より用途に踏み込んでいる | https://fda.innolitics.com/device/K212442 |
| Brainlab（Automatic Registration） | 2D X線から椎骨を見つけるAIを備え、2024年3月に認可。自社ナビと組み合わせて使う。xvr は特定のナビに縛られない | https://fda.innolitics.com/device/K234047 |
| Philips の自動重ね合わせ（研究時点で未発売） | 10人の評価で3人に手直しが必要だった。xvr の評価は骨盤・大腿骨・頭部・脳血管が中心で、椎骨を使った同じ条件の比較はない | https://pmc.ncbi.nlm.nih.gov/articles/PMC10363050 |
| Provect AI（3D-Anywhere） | 普通のCアームの画像から3D画像を作り、2026年7月に認可。術前CTがいらないため、xvr の前提そのものを省く代替手段 | https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253899.pdf |
| See All AI | Cアーム画像から3D画像を作る。3,300万ドルを調達。2025年5月の時点では未認可。術前CTがいらない | https://radiologybusiness.com/topics/artificial-intelligence/ai-startup-seeking-eliminate-need-pre-op-imaging-raises-33m |
| Precision Imaging（日本） | 人工股関節の手術向けに、既存のX線装置の画像からカップの位置を推定。日本でも同じ場面を狙う会社がすでにある | https://dealroom.co/news/172369-hirac-backs-japans-ai-hip-surgery-startup-precision-imaging/ |
| ImFusion | 医療機器会社向けの画像処理SDKと開発・薬事支援。部品として売る場合の直接の競合。2D/3D位置合わせ機能の範囲は確かめられなかった | https://www.imfusion.com/ |

資金: Cydar は2023年にシリーズAで1,150万ドル（https://www.medicaldevice-network.com/news/investors-inject-11-5m-into-cydars-augmented-reality-surgery-aid/）、See All AI は2025年に3,300万ドル（https://radiologybusiness.com/topics/artificial-intelligence/ai-startup-seeking-eliminate-need-pre-op-imaging-raises-33m）、Provect AI は2026年に700万ドル（https://www.auntminnie.com/clinical-news/digital-x-ray/news/15830239/provect-ai-wins-fda-clearance-for-3d-imaging-software）を調達した。

**参入の余地を探した結果**
- 「専用の3D撮影装置がない病院」: Augmedics は術前CTと普通の2D Cアームで使え、術中の3D撮影をいらなくした（https://www.massdevice.com/augmedics-fda-nod-ct-fluoro-registration/）。Provect AI は術前CTもいらない。
- 「いろいろな部位を1つで扱いたい機器会社」: 最も有望な切り口。ただし、機器会社が今の部品では足りないと述べる出典はなく、著者らがすでに手術ロボット会社と協業している（https://news.mit.edu/2026/new-ai-technique-could-make-minimally-invasive-surgeries-safer-more-precise-0916）。
- 「日本の病院」: 人工股関節では Precision Imaging が先に動いている。ほかの手術で空いているかは確かめられなかった。
- 「自動の重ね合わせが失敗する症例」: Philips の評価では10人中3人に手直しが必要だった（https://pmc.ncbi.nlm.nih.gov/articles/PMC10363050）。需要の手がかりだが、xvr が同じ症例で成功する証拠はない。

## 4. ビジネスモデル

- クラウド型ソフト: Cydar は計画作成から手術中の表示までをSaaSで提供する（https://fda.innolitics.com/device/K212442）。病院が払う形。
- SDKと受託: ImFusion は開発用ソフトと、研究開発・薬事の支援を機器会社に提供する（https://www.imfusion.com/）。機器会社が払う形。
- 既存装置への後付け: Provect AI はCアームの映像出力につなぐ端末とソフトを提供する（https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253899.pdf）。

どの会社も価格を確かめられなかったため、単価と粗利の試算はしない。始めるなら、研究用ツール、機器会社との共同開発、組み込みライセンスの順になる。計算は患者1人あたり数分のGPU利用なので計算費は小さいと見られるが、費用の中心は薬事、品質管理、装置ごとの接続確認になる（本分析の見立て）。

## 5. 提供の形

1. 手術ナビ・手術ロボットの会社が自社製品に組み込むSDK（開発者が使う）
2. 既存の透視装置の映像出力につなぐ院内端末。術前にCTを読み込み、手術室で医師が重ね合わせ表示を見る
3. 機器会社や大学が過去の画像で位置合わせの精度を測る研究用ツール（診療には使わない）

## 6. 技術スタック

- xvr / DiffDRR（PyTorch、MITライセンス）
- ResNet34 による位置推定と、微分可能なX線描画による微調整
- NVIDIA GPU（論文の追加学習は RTX 6000 Ada、院内の推定と微調整は RTX 3060）
- DICOM の入出力と、Cアームの映像取り込み・校正
- IEC 62304 に沿ったソフト開発、失敗検出、監査記録

## 7. 規模の分類

**large**。試作は公開コードで小さく作れるが、手術に使う製品には医療機器の認可、複数施設での試験、透視装置ごとの確認が要る。研究用ツールだけなら small で作れるものの、払う顧客を確かめられなかった。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 米国の脊椎外科医173人の調査で、68%がキャリアの中で手術する椎骨の位置を取り違えた経験があると答えた（手術中に直したものを含む）。ただし2014年の報道で、発生率そのものではない | https://medicalxpress.com/news/2014-04-wrong-level-localization-spine-surgey-rare.pdf |
| 市場規模と成長 | ○ | 調査会社3社とも成長を見込む。ただし金額は約14億〜108億ドルと大きく割れ、位置合わせソフトだけの市場は出典で確かめられない | https://www.gminsights.com/industry-analysis/surgical-navigation-systems-market |
| 競合と差別化 | × | 術前CTと2DのX線の位置合わせは、Augmedics が2024年に、Cydar が遅くとも2021年に米国で製品として認可を得ている。既存製品では足りない顧客と用途を出典で特定できず、論文にも市販品との比較がない | https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241481.pdf |
| 技術の成熟度（TRL の目安） | △ | TRL 4〜5 程度（本分析の見立て）。実画像で動くが、著者は対象の少なさを限界に挙げ、骨などの硬い部分の位置合わせに限られる | https://arxiv.org/html/2503.16309v2 |
| 必要な資金と期間 | △ | 近い会社は1,150万〜3,300万ドルを調達している。FDA の510(k)手数料は2027年度で28,653ドルだが、開発・試験・品質体制の費用は出典で確かめられなかった | https://www.fda.gov/industry/fda-user-fee-programs/medical-device-user-fee-amendments-mdufa-fees |
| 規制・法務 | △ | 近い製品は米国でクラスIIの510(k)を通っており道筋はある。日本でも治療に使うプログラムは医療機器に当たりうるため、該当性の確認が要る | https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241481.pdf |
| 知財とライセンス | △ | コードと重みはMITライセンス。一方で同じ分野に Globus Medical などの特許がある。xvr 自体の特許出願と、学習データの一部の商用条件は確かめられなかった | https://patents.google.com/patent/US12354263B2/en |
| 販売チャネル | △ | 手術機器会社への部品提供が現実的だが、著者らがすでに手術ロボット会社と協業している。病院へ直接売るなら透視装置ごとの接続確認も要る | https://news.mit.edu/2026/new-ai-technique-could-make-minimally-invasive-surgeries-safer-more-precise-0916 |
| 収益性（単価・継続性） | △ | 日本の画像等手術支援加算はナビゲーションで2,000点で、対象の手術に限られる。位置合わせソフト単体の価格と粗利の実例は見つからなかった | https://shirobon.net/medicalfee/latest/ika/r08_ika/r08i_ch2/r08i2_pa10/r08i2a_sec3/r08i2a3_K939.html |
| 主なリスクと打ち手 | △ | 大きな位置ずれを見逃すと患者の害になる。失敗の自動検出、医師の確認画面、複数施設での前向き試験が打ち手だが、どれも時間がかかる | https://arxiv.org/html/2503.16309v2 |

補足:
- 日本の審査期間（2024年度、速報）は、臨床データのある改良医療機器で8.9か月、臨床データのないもので6.0か月（https://www.meti.go.jp/shingikai/mono_info_service/medical_equipment_healthcare/pdf/007_03_02.pdf）。申請前の開発と試験の期間は含まない。
- 日本での該当性は、厚労省のガイドライン（https://www.mhlw.go.jp/content/11120000/001082227.pdf）に沿って個別に確認する。
- 血管の手術では、硬いカテーテルを入れると血管が変形し、術前画像と合わなくなることがある（https://www.siemens-healthineers.com/en-us/clinical-specialities/surgery/surgical-disciplines/evar3d）。硬い部分だけを合わせる xvr では、このずれを直せない。

### go に変わる条件
1. 市販の製品と同じ症例で比べ、既存品が失敗する症例で成功する結果が出る。
2. 日本の機器会社か病院が、今の製品では足りない用途を具体的に示す。
3. 手術中に使った前向き試験で、失敗を自動で見つけられると示される。

## 出典
- https://news.mit.edu/2026/new-ai-technique-could-make-minimally-invasive-surgeries-safer-more-precise-0916
- https://www.nature.com/articles/s41586-026-11045-x
- https://arxiv.org/html/2503.16309v2
- https://github.com/eigenvivek/xvr
- https://raw.githubusercontent.com/eigenvivek/xvr/main/README.md
- https://raw.githubusercontent.com/eigenvivek/xvr/main/LICENSE
- https://huggingface.co/eigenvivek/xvr
- https://www.cancerimagingarchive.net/collection/fdg-pet-ct-lesions/
- https://www.mordorintelligence.com/industry-reports/surgical-navigation-systems-market
- https://www.gminsights.com/industry-analysis/surgical-navigation-systems-market
- https://www.marketsandmarkets.com/Market-Reports/image-guided-navigation-market-129650813.html
- https://www.yakuji.co.jp/entry133486.html
- https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241481.pdf
- https://www.massdevice.com/augmedics-fda-nod-ct-fluoro-registration/
- https://fda.innolitics.com/device/K234047
- https://fda.innolitics.com/device/K212442
- https://www.medicaldevice-network.com/news/investors-inject-11-5m-into-cydars-augmented-reality-surgery-aid/
- https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253899.pdf
- https://www.auntminnie.com/clinical-news/digital-x-ray/news/15830239/provect-ai-wins-fda-clearance-for-3d-imaging-software
- https://radiologybusiness.com/topics/artificial-intelligence/ai-startup-seeking-eliminate-need-pre-op-imaging-raises-33m
- https://dealroom.co/news/172369-hirac-backs-japans-ai-hip-surgery-startup-precision-imaging/
- https://www.imfusion.com/
- https://pmc.ncbi.nlm.nih.gov/articles/PMC10363050
- https://www.siemens-healthineers.com/en-us/clinical-specialities/surgery/surgical-disciplines/evar3d
- https://medicalxpress.com/news/2014-04-wrong-level-localization-spine-surgey-rare.pdf
- https://shirobon.net/medicalfee/latest/ika/r08_ika/r08i_ch2/r08i2_pa10/r08i2a_sec3/r08i2a3_K939.html
- https://www.meti.go.jp/shingikai/mono_info_service/medical_equipment_healthcare/pdf/007_03_02.pdf
- https://www.fda.gov/industry/fda-user-fee-programs/medical-device-user-fee-amendments-mdufa-fees
- https://www.mhlw.go.jp/content/11120000/001082227.pdf
- https://patents.google.com/patent/US12354263B2/en
