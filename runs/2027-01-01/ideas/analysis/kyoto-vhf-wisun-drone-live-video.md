# 圏外を飛ぶドローンのライブ映像を VHF 帯で送る無線（京都大学）の事業性の検討

- 判定: **no-go**
- 規模: large
- 理由: 携帯の圏外で小型ドローンの映像を送りたいという公共の需要は国の実験報告で確かめられ、既存の公共ブロードバンド無線機は搭載物が重いという隙間もある。しかし、この無線（VHF-IoT）は商用で使うための制度がまだ整っておらず、目標は2026年度中、放送事業者は日程にこだわらない慎重な検討を求めている。飛行中の映像伝送も約50mでしか確かめられていないため、現時点では no-go とする。

想定した用途は、携帯電話が届かない災害現場や山間部で、自治体・消防・国の事務所・インフラ会社が、ドローンの映像を離れた場所で見るための無線機と地上局である。

## 1. 研究の中身

- 京都大学は、VHF帯の狭帯域IoT通信（VHF-IoT）に国際規格 Wi-SUN FAN を適用した無線機を作り、飛行中のドローンから HD（1,280×720）、10fps の映像を10分以上送った（https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf）。
- 通信速度は、帯域幅400kHzで600kbps、1,200kHzで2,400kbpsである（https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf）。同じ研究室の2026年5月の実験は400kHzで150kbpsだった（https://www.kyoto-u.ac.jp/sites/default/files/2026-05/web-2605-Harada-a4164bbfca80b2c193d7d9784186bae4.pdf）。
- 新しいのは、映像パケットをまとめて送る方法と、重要なフレームを優先する送信制御を組み合わせた点である（https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf）。それぞれがどれだけ効いたかを切り分けた数値はない。
- 国の報告書がドローン用に想定した映像は QVGA・10fps 程度なので（https://www.soumu.go.jp/main_content/001044323.pdf）、HD で送れたことには意味がある。
- **実際に飛ばして確かめた伝送距離は約50mである。** 10km超は期待、数km規模の試験は今後の予定とされる（https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf）。
- 5月の約34kmの成功は、地上に固定した2地点間・見通し内・出力5W・FSK変調での結果である（https://www.kyoto-u.ac.jp/sites/default/files/2026-05/web-2605-Harada-a4164bbfca80b2c193d7d9784186bae4.pdf）。上空の出力は1W以下に限られるため（https://www.soumu.go.jp/main_content/001044323.pdf）、そのままドローンには当てはめられない。
- **2,400kbps の結果は、答申された条件のままではドローンに使えない。** 1,200kHz幅を使えるのは170MHz側だけで、この側は上空利用がない前提である。上空で使える220MHz側は400kHz幅までになる（https://www.soumu.go.jp/main_content/001044323.pdf）。
- 特許、利用許諾、査読論文、公開コードの記載は発表資料にない。研究の一部は総務省の研究開発の成果である（https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf）。

### 評価実験の中身

**京都大学のドローン飛行実験（2026年9月発表）（用途との一致: partial）**

- 問題: 飛行中のドローンのカメラ映像を入力し、VHF帯の無線で地上へ送り、HD・10fpsの映像が途切れず表示・録画できるかを確かめる。
- 比べた条件: 他方式との比較実験ではない。確かめた設定は、220MHz帯（1W、帯域幅400kHz、600kbps）と170MHz帯（250mW、1,200kHz、2,400kbps）の2つ。高度は25mと50m。圧縮やパケット集約を外した場合との比較、遅延、パケット誤り率は記載なし。
- 原文: 「今回の伝送距離は約 50 m でしたが、今後は VHF 帯の長距離伝送特性を活かし、数 km 規模の伝送距離を視野に入れ」（https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf）
- 用途との違い: 用途は数km先や見通し外の現場だが、実験は約50mで、遮蔽物や距離を変えた試験は今後の予定である。

**近畿地方整備局の狭帯域IoT通信によるドローン映像伝送（奈良県赤谷地区、2025年に報告）（用途との一致: partial）**

- 問題: 崩落現場を飛ぶドローンのカメラ映像を入力し、V-High帯の狭帯域無線で地上へ送り、河道・車両・崩落が見て分かるか、遅延、受信電界強度、パケット誤り率を測る。
- 比べた条件: 受信した低画質の映像と、同じ飛行で機体内に保存した元の映像を見比べた。距離は約100mから約1kmまで変えて電波の強さを測った。京都大学の今回の方式（OFDM、独自の映像制御）は使っていない。
- 原文: 「狭帯域IoT通信システムで実現が期待される長距離・目視外での伝送試験の実施は行わず、伝送映像の品質評価に特化した実験とした」（https://www.kkr.mlit.go.jp/plan/happyou/thesises/2025/phl330000001qylk-att/a1755497209223.pdf）
- 用途との違い: 災害現場の映像把握という作業は同じだが、目視内・約1kmまでで、今回の研究とは別の無線装置を使っている。

近畿地方整備局の実験では、河道や走行車両は十分に見え、崩落もおおむね見えた。遅延は約700ミリ秒だった。一方、高い位置からは小規模な災害が見えにくくなる可能性があるとしている（https://www.kkr.mlit.go.jp/plan/happyou/thesises/2025/phl330000001qylk-att/a1755497209223.pdf）。

## 2. 市場

- 国内のドローン活用サービス・ソリューション（点検、測量、監視、防災などを含む。無線機だけの市場ではない。矢野経済研究所）: 2024年度 291億円、2025年度見込 345億円、2030年度予測 880億円（https://www.yano.co.jp/market_reports/C67118000）
- 国内のドローンビジネス全体（機体、サービス、周辺サービス。農業やショーも含む。インプレス総合研究所）: 2024年度見込 4,371億円、2030年度予測 1兆195億円（https://www.logi-today.com/747536）
- 世界のドローン通信（指令・制御、測位、群制御など。地上網と衛星の両方。MarketsandMarkets）: 2025年 26.7億ドル、2030年予測 40.9億ドル（年平均8.8%）（https://www.marketsandmarkets.com/PressReleases/drone-communication.asp）

矢野経済研究所の2030年度の予測値は https://www.logi-today.com/906910 による。3つの数字は含む範囲が違い、直接は比べられない。

研究がそのまま取れる市場は、携帯の圏外でドローンを飛ばし、自営の通信網を持つ理由がある公共機関とインフラ事業者に限られる。この範囲の市場規模の数字は見つからなかった。参考として、ドローンを活用する消防本部は2021年6月時点で383本部（52.9%）だった（https://www.fdma.go.jp/publication/ugoki/items/rei_0402_14.pdf）。これより新しい全国の数字は確認できていない。

## 3. 競合と実装例

- KDDI・KDDIスマートドローン（衛星直接通信対応のドローン通信、SmartDrone Charter）: 2027年春から圏外の遠隔運航を先行提供し、2027年内に次世代衛星への対応と映像のリアルタイム伝送を目指す。VHF-IoTは通信会社や衛星に頼らない自営網にできる点が違うが、地上局の設置が要る。（https://www.watch.impress.co.jp/docs/news/2161607.html）
- 公共ブロードバンド無線機（国際電気。旧・日立国際電気）: 0.5〜3Mbps程度でHD、最大30km程度と性能は上で、制度も運用中。ただし資料に載る機器は約2.5〜7kg。VHF-IoTは帯域が狭く、小型機に載せられる可能性があるが、京都大学の無線機の重さは公表されていない。（https://www.soumu.go.jp/main_content/000956838.pdf）
- ハイテクインター RM5700（5.7GHz帯）: 最大82.8Mbps、出力1Wで、小型の組み込み型もあり、すぐ買える。VHFは森林や地形の遮蔽に強いと期待されるが、同じ現場で比べた試験は見つからない。（https://businessnetwork.jp/article/39260）
- Maris-Tech Mars-RF-HD（イスラエル）: LoRaなどの狭い帯域でドローン映像を送る搭載品を2026年6月に発表。防衛向けが中心。日本のVHF-IoTへの対応は確認できず、画質や速度の数値も確認できなかった。（https://briefglance.com/companies/maris-tech-ltd/pulses/51576）

補足:

- 公共ブロードバンドは2021年1月の制度改正で上空でも使えるようになった（https://businessnetwork.jp/article/13539）。
- RM5700 の5kmの映像伝送と、36gの組み込み型は、発売前の2023年の記事による（https://businessnetwork.jp/article/14230）。2026年12月発売の一体型は312g、価格はオープンである（https://businessnetwork.jp/article/39260）。

### 参入の余地はあるか

- 余地を示す材料はある。近畿地方整備局の実験では、公共ブロードバンドを積んだ中継用ドローンは約6km先への伝送に成功したが、搭載重量7.5kg、飛行15分（うち映像伝送は約5分）が課題とされた（https://www-1.kkr.mlit.go.jp/plan/happyou/thesises/2023/lbhrsn000000m79u-att/a1684914003643.pdf）。
- 同じ整備局は2025年の報告で、既存ドローンの通信は1〜2km程度で、災害時は携帯網も使えない可能性が高いとして、VHF-IoT の実験を行った。専用の機体はまだ存在しないとも書いている（https://www.kkr.mlit.go.jp/plan/happyou/thesises/2025/phl330000001qylk-att/a1755497209223.pdf）。
- つまり「圏外の災害現場で、軽い機体から自営の回線で映像を送りたい国の事務所」には、既存のものが十分に応えていない。
- ただし余地が開いたままとは限らない。KDDI は2027年内に衛星経由の映像伝送を目指し（https://www.watch.impress.co.jp/docs/news/2161607.html）、国は次世代の公共ブロードバンドを2027年度まで研究開発する（https://www.soumu.go.jp/main_content/001092440.pdf）。その計画には機器の小型化が含まれる（https://www.soumu.go.jp/main_content/001044322.pdf）。

## 4. ビジネスモデル

- 上空通信の月額・年額課金: KDDIスマートドローンの上空モバイル通信（月額49,800円、年額480,000円、従量プランは3GBまで月24,800円。別に基本料金150,000円）（https://www.drone.jp/?p=87876）
- 上空通信の従量課金: NTTドコモ LTE上空利用プラン（120GBまで月49,800円、税込）（https://www.docomo.ne.jp/charge/lte-joukuriyou-plan/）
- 機器の一括販売（公共調達）: 近畿地方整備局による公共ブロードバンド移動通信システムの購入（一般競争入札、2020年。落札額は未確認）（https://www.kkr.mlit.go.jp/n_info/ad/buppin-ekimu/ol9a8v0000025an4-att/koukyouburoodobanndo.pdf）

- 払うのは、国の事務所、消防、自治体、電力会社などになる。機器の販売に、年額の保守と訓練を足す形が考えられる。
- 粗利は、無線機の部品（とくにフィルタ）の原価と、現場対応の人件費で決まる。実際の原価や粗利率を示す出典はない。
- 始めるなら、大学や整備局との実証への参加、実験用の免許での現場試験、制度ができた後の機器販売の順になる。

## 5. 提供の形

- ドローン搭載無線機と可搬型の地上局のセット: 整備局や消防が、圏外の崩落現場や林野火災の上空映像を現地本部で見る
- 既存ドローンへの組み込みモジュール: 国産ドローンのメーカーが、圏外用の予備回線として載せる
- 地上局の保守つき貸し出し: ダム、送電線、河川の管理者が、点検や出水の時期だけ使う

## 6. 技術スタック

- Wi-SUN FAN 1.1 対応の無線チップまたはソフトウェア無線（SUN OFDM）
- 220MHz帯の送信増幅器と、不要な電波を抑える狭帯域フィルタ
- H.265 などの低ビットレート映像圧縮と、重要なフレームを優先する送信制御
- 小型のLinux基板、MAVLink によるドローンとの連携
- モーター雑音の遮蔽、VHF用アンテナ、可搬型の地上局
- IPv6 のマルチホップ網、暗号化、映像表示用のWebアプリ

## 7. 規模の分類

large。無線機の設計、技術基準への適合、量産、公共調達への対応がそろって必要で、ソフトウェアだけでは始められない。映像圧縮の部品だけなら小さく作れるが、使う無線の制度がなければ売り先がない。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 近畿地方整備局は、既存ドローンの通信は1〜2km程度で、災害時は携帯網も使えない可能性が高いとして、「全国で初めて」とする実証実験を行った。今治市の消防を扱う個人の意見にも、林野火災での自営の映像転送への期待がある。 | https://www.kkr.mlit.go.jp/plan/happyou/thesises/2025/phl330000001qylk-att/a1755497209223.pdf |
| 市場規模と成長 | △ | 国内のドローン活用サービスは2025年度見込345億円で伸びているが、圏外の映像伝送だけの市場規模は見つからなかった。 | https://www.yano.co.jp/market_reports/C67118000 |
| 競合と差別化 | △ | 公共ブロードバンド搭載の中継ドローンは、搭載重量7.5kg、飛行15分が課題とされ、小型・軽量なら余地がある。ただし国は次世代の公共ブロードバンドを2027年度まで研究開発し、機器の小型化も対象になっている。KDDIも2027年内の映像伝送を目指す。 | https://www-1.kkr.mlit.go.jp/plan/happyou/thesises/2023/lbhrsn000000m79u-att/a1684914003643.pdf |
| 技術の成熟度 | △ | TRL 5 前後（筆者の目安）。飛行中の映像伝送は約50mまでで、数kmや遮蔽物のある試験は今後の予定。約34kmの成功は、地上間・見通し内・5W・別の変調方式の結果である。 | https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf |
| 必要な資金と期間 | △ | 無線機の開発、認証、現場試験が要る。規格を満たすフィルタは大型化と大幅なコスト増につながりうると、無線機メーカーのサーキットデザインが指摘している。費用を示す出典は見つからなかった。 | https://www.soumu.go.jp/main_content/001043670.pdf |
| 規制・法務 | × | VHF-IoTの制度整備は2026年度中が目標で、2026年10月に意見募集の結果が公表された改正は公共ブロードバンド用である。商用の免許・登録の条件が決まっておらず、今は売っても顧客が運用できない。放送事業者は日程にこだわらない検討を求め、認証に必要な測定方法の確立も課題に残る。 | https://www.soumu.go.jp/main_content/001092440.pdf |
| 知財とライセンス | △ | 映像圧縮と送信制御は大学独自の技術と説明されるが、特許、利用許諾、公開コードの記載はない。事業化には大学との交渉が要る。 | https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf |
| 販売チャネル | △ | 整備局は無線機を一般競争入札で買っている。消防のドローンには2030年度まで緊急防災・減災事業債が使えるが、VHF-IoT無線機が対象になるかは確認できていない。 | https://www.fdma.go.jp/laws/tutatsu/items/20260331_shoubou110.pdf |
| 収益性 | △ | 上空のモバイル通信は月額49,800円の例がある。災害時だけの利用では継続収入になりにくい。VHF-IoTの製品価格や粗利を示す出典はない。 | https://www.drone.jp/?p=87876 |
| 主なリスクと打ち手 | △ | 災害時に公共ブロードバンドが近くで使われると、VHF-IoT側が干渉を許容する必要がある。機体のモーター雑音でも通信が悪化した。遮蔽、回線の併用、現場での干渉試験が先に要る。 | https://www.soumu.go.jp/main_content/001044323.pdf |

### 規制の状況（× の理由）

- 2025年12月に技術的条件の一部答申が出た（https://www.soumu.go.jp/main_content/001044322.pdf）。これは技術の条件で、使うための免許・登録の制度ではない。
- 2026年10月9日に意見募集の結果が公表された省令改正は、公共ブロードバンドの周波数拡張に関するものである（https://www.soumu.go.jp/menu_news/s-news/01kiban13_02000138.html）。
- 総務省の計画案（2026年9月）は、公共ブロードバンドを「令和8年内」、狭帯域IoTを「令和8年度中を目途」と分けて書いている（https://www.soumu.go.jp/main_content/001092440.pdf）。
- 民放連、TBSテレビなどは、日程にこだわらず丁寧に検討するよう求め、総務省は「慎重かつ丁寧に制度整備を行ってまいります」と答えた（https://www.soumu.go.jp/main_content/001106136.pdf）。
- 総務省の担当は、一律で登録局として管理する方向を検討すると説明した（https://www.soumu.go.jp/main_content/001043676.pdf）。誰でも免許なしで使える無線にはならない可能性がある。
- 認証の対象にするには、不要な電波の強さを測る方法を確立する必要がある（https://www.soumu.go.jp/main_content/001044323.pdf）。
- 顧客の課題の欄で触れた今治市の消防に関する意見は、個人名義のもので、市の公式見解ではない（https://www.soumu.go.jp/main_content/001043670.pdf）。

### 判定が変わる条件

- VHF-IoT の省令が施行され、使える人、手続き、上空利用の条件が決まること。
- 220MHz帯・1W・400kHz の条件で、数km先や見通し外を飛ぶドローンから映像を送れた結果が、誤り率と遅延つきで公表されること。
- 搭載する無線機の重さと価格が分かり、5.7GHz帯の製品や衛星より有利な現場を示せること。
- 整備局や消防が、VHF-IoT の映像伝送を条件にした調達や実証の募集を出すこと。

制度整備の目標は2026年度中なので、2027年4月以降に見直す価値がある。

## 使った出典

- https://www.kyoto-u.ac.jp/ja/research-news/2026-09-28-1
- https://www.kyoto-u.ac.jp/sites/default/files/2026-09/web-2609-Harada-c51c3c3e2a52343c1154106684836754.pdf
- https://www.kyoto-u.ac.jp/sites/default/files/2026-05/web-2605-Harada-a4164bbfca80b2c193d7d9784186bae4.pdf
- https://www.soumu.go.jp/main_content/001044323.pdf
- https://www.soumu.go.jp/main_content/001044322.pdf
- https://www.soumu.go.jp/main_content/001043670.pdf
- https://www.soumu.go.jp/main_content/001043676.pdf
- https://www.soumu.go.jp/main_content/001092440.pdf
- https://www.soumu.go.jp/main_content/001106136.pdf
- https://www.soumu.go.jp/menu_news/s-news/01kiban13_02000138.html
- https://www.kkr.mlit.go.jp/plan/happyou/thesises/2025/phl330000001qylk-att/a1755497209223.pdf
- https://www-1.kkr.mlit.go.jp/plan/happyou/thesises/2023/lbhrsn000000m79u-att/a1684914003643.pdf
- https://www.soumu.go.jp/main_content/000956838.pdf
- https://businessnetwork.jp/article/13539
- https://www.watch.impress.co.jp/docs/news/2161607.html
- https://businessnetwork.jp/article/39260
- https://businessnetwork.jp/article/14230
- https://briefglance.com/companies/maris-tech-ltd/pulses/51576
- https://www.yano.co.jp/market_reports/C67118000
- https://www.logi-today.com/906910
- https://www.logi-today.com/747536
- https://www.marketsandmarkets.com/PressReleases/drone-communication.asp
- https://www.fdma.go.jp/publication/ugoki/items/rei_0402_14.pdf
- https://www.fdma.go.jp/laws/tutatsu/items/20260331_shoubou110.pdf
- https://www.drone.jp/?p=87876
- https://www.docomo.ne.jp/charge/lte-joukuriyou-plan/
- https://www.kkr.mlit.go.jp/n_info/ad/buppin-ekimu/ol9a8v0000025an4-att/koukyouburoodobanndo.pdf
