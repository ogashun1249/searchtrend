# ntt-4k-small-object-lsi 事業分析（2026-12-15）

対象研究: NTT「遠方小物体の検知可能距離を従来比3倍以上に拡大する映像監視技術」（2026-10-27）
https://group.ntt/jp/newsrelease/2026/10/27/261027b.html

## 判定
- verdict: **no-go**
- scale: **large**
- 理由: 中核が NTT の独自 LSI で、製品の Engineering Sample 提供が「2026年度内に予定」の段階にとどまる（https://group.ntt/jp/newsrelease/2026/10/27/261027b.html）。実証は公開データセットを4Kにアップスケールした1分間の映像だけで、実環境の評価がない。さらに、4K を複数本処理でき VLM にも対応する汎用エッジ SoC（Ambarella CV7、サンプル提供済み）や、画像を分割して推論する OSS（SAHI）があるため、小規模事業者がこの研究を使っても、出典で確かめられる差別化が言えない。主な顧客は道路・空港を管理する事業者で、NEXCO の実証も大手ベンダーが担っている。小資本で参入できる余地は確認できなかった。

## 1. 研究の中身
- 何が新しいか: 独自の「超高精細映像AI推論LSI」で 4K 映像を縮小せずに 30fps で検出・追跡し、位置・速度・移動方向を推定する。詳しい判断が必要な対象についてだけ、4K のまま切り出した画像（320×320 画素）と動きの情報を VLM に渡す（イベントドリブン処理）。出典: https://group.ntt/jp/newsrelease/2026/10/27/261027b.html
- 示された数値:
  - 検知可能距離は従来の縮小方式の3倍以上。
  - 平常時の消費電力は 20W 以下。
  - 事故の瞬間を含む1分間（1,800フレーム）の映像で VLM への入力は34回。全フレームを入力する場合より約98.1%少ない。4K 全体を VLM に入れた場合は事故を判断できず、この方式では判断できた。出典は同上。
- 実証の条件: 映像は A9-dataset（C. Creß ら、2022年、IEEE IV）を 4K にアップスケールしたもの。実際の 4K カメラ映像や実フィールドでの評価ではない（同上）。
- 元になった LSI（2025-04-11 発表）の仕組み: 4K（3840×2160）を推論サイズに分割して推論し、全体を縮小した推論結果と合成する。フレーム間の相関を使って演算量を減らす。YOLOv3 で 30fps、消費電力は 20W 以下。当時は「2025年度内に製品化予定」とされ、主な用途はドローン（高度150mからの人の検知）。出典: https://group.ntt/jp/newsrelease/2025/04/11/250411a.html
- 製品化: NTTイノベーティブデバイスが、2026年度内に本 LSI を搭載した製品の Engineering Sample を提供する予定（https://group.ntt/jp/newsrelease/2026/10/27/261027b.html）。
- ライセンスと特許: プレスリリースに記載はない。論文やコードの公開も確認できなかった。第三者が使うには NTT 側の製品（ES）を調達する必要がある。

## 2. 市場
| 数字 | 範囲 | 出典 |
|---|---|---|
| 72億ドル（2025年）、2033年に338億ドル、CAGR 22.3%（2026〜2033年） | 世界の AI 映像監視（ソフト、ハード、サービス） | https://grandviewresearch.com/industry-analysis/artificial-intelligence-ai-video-surveillance-market-report |
| 56億ドル（2023年）、2028年に163億ドル、CAGR 23.7% | 世界の AI in Video Surveillance（AIカメラ、VMS、映像解析、VSaaS）。取得した版は旧い可能性がある | https://www.marketsandmarkets.com/PressReleases/ai-in-video-surveillance.asp |
| 2,254億円（2024年度）、2,529億円（2025年度見込み）、4,362億円（2030年度予測） | 国内の監視カメラ／システム総市場（カメラ、NVR、VMS、VCA画像解析、クラウドカメラ。ベンダー出荷額ベース、工事・保守を含まない） | https://www.yano.co.jp/press-release/show/press_id/3982 |

- 2つの調査会社は、対象年も市場の範囲も違う。そのため数字をそのまま比べることはできない。
- 矢野経済研究所は、AI がすでに標準仕様になりつつあり、エッジ AI カメラが普及していると指摘している（同上）。
- SAM（言葉で絞り込む）: 上の市場のうち、「1台の固定カメラで数百m〜km先の小さな対象を見たい屋外の広域監視」に当たる部分。道路管理者（NEXCO や国・自治体）、空港、港湾、鉄道、発電所や工場の外周などが該当する。この部分の金額を示す出典は見つからなかったため、数字は作っていない。

## 3. 競合と実装例
- **NEXCO 東日本・中日本の事故・落下物の自動検知**: 2020年に富士通、オムロンソーシャルソリューションズ、センスタイムジャパン、日立国際電気の4社が実証した。旋回・ズームする監視カメラ映像から事故や落下物を検知する。トンネル内ではすでに自動検知が導入済み。https://www.e-nexco.co.jp/en-US/pressroom/head_office/2020/1028/00008642.html
  - この研究を使った場合の違い: 固定 4K カメラ1台で、より遠くの小さな落下物や人を拾い、状況の判断を VLM に任せられる可能性がある。ただし、その主体になるのは顧客と取引のある大手ベンダーである。
- **Highway Ai-MONITOR（NEXCO 中日本グループ）**: 工事規制エリアへの侵入車両を最大250m上流から検知する可搬型機器。NETIS 登録あり。価格は記載なし。https://www.c-nexco.co.jp/ko/corporate/tech-solutions/product/detail_0422.html
  - 違い: 検知距離を延ばせる可能性がある。ただし用途が狭く、提供者はすでに道路会社のグループ内にいる。
- **Ambarella CV7（2026年1月、CES）**: 最大 8Kp60 を処理し、セキュリティカメラでは 4Kp30 を4本以上扱える。トランスフォーマーと VLM に対応し、サンプルは提供済み。https://embeddedcomputing.com/technology/processing/chips-and-socs/ambarella-showcases-cv7-edge-ai-vision-soc-at-ces-2026
  - 違い: NTT 方式は 4K 全画素で小物体を検出し、VLM を起動する回数を減らす点が強みとされる。しかし、同じ条件で CV7 と比べた数字は出ていない。差別化は確かめられない。
- **Ambarella N1（2024年1月）**: 10億〜340億パラメータのマルチモーダル LLM をエッジで動かす SoC。用途として映像セキュリティ解析を挙げている。https://www.nasdaq.com/press-release/ambarella-brings-generative-ai-capabilities-to-edge-devices-introduces-n1-system-on
- **SAHI（OSS）**: 大きな画像を分割して推論し、小物体を検出しやすくするライブラリ。ultralytics などに対応する。https://github.com/obss/SAHI （ライセンスの種類はページから確認できなかった）
  - 違い: SAHI は GPU 上のソフトウェアで同じ発想を実現する。NTT の利点は 20W 以下・30fps というエッジでの電力効率に限られる。
- **Coram（米国スタートアップ）**: シリーズBで3,500万ドルを調達し、累計は6,600万ドル。既存カメラを使い、テキストによる映像検索から自律型のセキュリティエージェントへ広げている。米国とカナダで1,500以上のサイトに導入。https://www.businesswire.com/news/home/20260610812247/en/
  - 違い: Coram が狙うのは屋内・施設の警備で、遠方の小物体の検知は扱っていない。一方で「必要な時だけ高度な AI に判断させる」ソフトウェアは、すでに資金のある企業が手がけている。

差別化のまとめ: 研究の強みは「低消費電力のエッジで、4K 全画素から小物体を検出すること」と「VLM の起動を減らすこと」の組み合わせ。ただしハードウェア（LSI）は NTT が持っており、外部の事業者が独自性を出せるのはその上のアプリケーションだけになる。そのアプリ層では、上記の企業が先行している。

## 4. ビジネスモデル（参考例）
1. **ハードウェア販売＋保守（インフラ調達）**: 道路管理者が監視機器を購入し、保守契約を結ぶ。例は Highway Ai-MONITOR（https://www.c-nexco.co.jp/ko/corporate/tech-solutions/product/detail_0422.html）。払うのは道路会社や自治体。粗利は機器の差益と保守料から出る。立ち上げは、実証 → 仕様書の策定 → 入札・本格導入の順になる（NEXCO も「仕様書を策定して本格導入」と述べている。https://www.e-nexco.co.jp/en-US/pressroom/head_office/2020/1028/00008642.html）。
2. **既存カメラ＋ソフトのプラットフォーム（hardware-enabled software）**: 例は Coram（https://www.businesswire.com/news/home/20260610812247/en/）。払うのは施設の運営者で、拠点ごとの継続課金と見られる（価格は非公開）。
3. **SoC ベンダー＋カメラ OEM のエコシステム**: 例は Ambarella（https://embeddedcomputing.com/technology/processing/chips-and-socs/ambarella-showcases-cv7-edge-ai-vision-soc-at-ces-2026）。チップを OEM に売り、OEM がカメラ製品として売る。NTT イノベーティブデバイスはこの立ち位置に当たる。

## 5. 提供の形（案）
1. **LSI 搭載の固定 4K エッジ箱＋VLM サーバ（オンプレミス）**: 道路管制センターの担当者が、落下物、逆走、歩行者の侵入を遠方の段階で知る。
2. **空港・港湾の外周監視**: 少ないカメラ台数で広い範囲を見て、侵入者やドローンなどの小さな対象を VLM で判定する。
3. **既存の VMS へのプラグイン**: 検知イベントと 4K の切り出し画像を、既存の監視ソフトの画面に通知する。

## 6. 技術スタック
- NTT の超高精細映像AI推論LSI（Engineering Sample の調達が必要）、または GPU＋SAHI のような分割推論で代用する
- 物体検出・追跡モデル（YOLO 系＋多物体追跡）
- VLM（オンプレミスで動くオープンウェイト系、またはクラウド API）
- 4K 固定 IP カメラ、エッジ箱、VMS 連携（ONVIF など）
- 運用の基盤（イベントの保存、通知、管制システムへの連携）

## 7. 規模の分類
**large**。中核が専用 LSI で、ES は未提供。顧客は道路・空港などの公共インフラで、実証から仕様化、入札まで長い期間がかかり、実績のある大手 SIer を通す必要がある。数人・数千万円規模で MVP を作って売れる形ではない。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 道路会社は24時間365日の人による監視に AI 検知を組み合わせ、全線を監視することを目指している。屋外では検知率が下がる課題がある | https://www.e-nexco.co.jp/en-US/pressroom/head_office/2020/1028/00008642.html |
| 市場規模と成長 | ○ | 世界の AI 映像監視は CAGR 22.3%。国内の監視カメラ市場は2030年度に4,362億円の予測 | https://grandviewresearch.com/industry-analysis/artificial-intelligence-ai-video-surveillance-market-report / https://www.yano.co.jp/press-release/show/press_id/3982 |
| 競合と差別化 | × | 汎用 SoC（CV7、VLM 対応）、OSS の分割推論（SAHI）、大手ベンダーの道路監視が先行している。同じ条件での比較データがなく、外部事業者として差別化が言えない | https://embeddedcomputing.com/technology/processing/chips-and-socs/ambarella-showcases-cv7-edge-ai-vision-soc-at-ces-2026 / https://github.com/obss/SAHI |
| 技術の成熟度（TRL） | × | 目安は TRL 4〜5。評価はアップスケールした公開映像1本だけで、製品は「2026年度内に ES 提供予定」 | https://group.ntt/jp/newsrelease/2026/10/27/261027b.html |
| 必要な資金と期間 | × | 専用ハードの調達、屋外の実証、仕様化から入札までに数年かかる見込み（具体的な金額の出典はない） | https://www.e-nexco.co.jp/en-US/pressroom/head_office/2020/1028/00008642.html |
| 規制・法務 | △ | 公共空間を撮影するため、映像中の人物の個人情報の扱いが必要になる。クラウド VLM に送る場合はデータの越境も確認が要る。具体的な規制文書は今回確認していない | |
| 知財とライセンス | △ | LSI と方式は NTT のもの。提供条件は非公開 | https://group.ntt/jp/newsrelease/2026/10/27/261027b.html |
| 販売チャネル | × | 道路会社の実証は富士通、日立国際電気などの大手が担っている。新規参入の事業者が直接入る経路は見えない | https://www.e-nexco.co.jp/en-US/pressroom/head_office/2020/1028/00008642.html |
| 収益性（単価・継続性） | △ | 公共インフラは単価が高く保守料も続くが、案件の数は少なく獲得までが長い。価格の出典はない | |
| 主なリスクと打ち手 | △ | リスクは、実環境（夜間、悪天候、陽炎）での性能が未確認であること、LSI の供給を1社に依存すること。打ち手は、GPU＋分割推論で先に PoC を行い、NTT 系 SIer と組むこと | |

× が4つあるため no-go。大企業（NTT グループ、大手 SIer、カメラメーカー）が担う large 案件としては筋がある。

## 確かめられなかったこと
- LSI と ES の価格、提供条件、ライセンス。2025年度内とされていた初代 LSI の製品化が実際に行われたか。
- 屋外の広域監視（道路・空港）に限った SAM の金額。
- 実環境での検知性能。CV7 や GPU＋SAHI と同じ条件で比べたデータ。
- SAHI のライセンスの種類（ページに記載なし）。
- MarketsandMarkets の数字は 2023 年基準の版で、最新版かどうか確認できていない。
