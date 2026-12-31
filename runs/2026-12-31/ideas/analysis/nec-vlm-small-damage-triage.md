# 現場画像に小さく写る被害の絞り込み（NEC の VLM 技術）の事業性の検討

- 判定: **no-go**
- 規模: small
- 理由: NEC の「5,035枚を平均544枚に」は確認枚数の削減で、見落とし率も、従来手法との比較の数値も公表されていない。公開論文で確かめられる小さな対象への改善は小さく、公開コードは研究目的限定である。検知項目を増やしたいという自治体の要望はあるが、NEC 自身を含む既存事業者が同じ顧客と車載映像をすでに持っており、既存のものでは足りずに新規の事業者へ対価を払う顧客を出典で示せなかったため no-go とする。

想定した用途は、自治体や道路管理者が、巡回車の映像から被害の写る画像だけを言葉で絞り込むサービスである。

## 1. 研究の中身

- 発表は2つの技術からなる。物体の領域情報を特徴抽出に反映して小さな部分を捉える技術と、VLM 自身が作った説明文を併せて学習し、忘却を抑えながら事象を足す技術である（https://jpn.nec.com/press/202610/20261014_01.html）。
- NEC は、画像面積の10%以下の小さな部分を、従来の VLM が対応できる30〜40%程度の大きさと同等の精度で把握できるとする。精度の数値は載っていない（https://jpn.nec.com/press/202610/20261014_01.html）。
- 5,035枚を平均544枚に絞り、約7時間の確認を約45分にしたとする。1枚5秒の換算で、実際に人が作業した時間ではない（https://jpn.nec.com/press/202610/20261014_01.html）。
- この数字だけでは有用性を判断できない。被害の写る画像が、除かれた約4,500枚にどれだけ残ったかが公表されていないためである。
- 1つ目の技術の論文（ECCV 2024）では、物体が10%未満の画像での R@1 が、Flickr-30K で 81.33 から 84.00、COCO で 59.87 から 60.17 に上がった（https://arxiv.org/html/2407.12346 の Table 1）。
- 同論文は、Flickr でこの区分の画像は全体の約1.5%だとする。テスト画像1,000枚なら約15枚、説明文で約75件なので、81.33 から 84.00 への差は約2件分に当たる（件数は筆者の計算。https://arxiv.org/html/2407.12346）。
- 2つ目の技術の論文「CaPCL」（ECCV 2026）は本文を見つけられず、unverified とした。判定の根拠に使っていない。
- 公開コードは研究目的限定で、商用利用を禁じている（https://raw.githubusercontent.com/NEC-N-SOGI/query-perturbation/main/LICENSE）。発表に特許の記載はなく、有無は確認できていない。
- NEC のページは curl では開けず、WebFetch の抽出結果で読んだ。原文の引用もその結果による。

### 評価実験の中身

**NEC の自社検証（東日本大震災の車載カメラ画像 5,035枚）（用途との一致: partial）**

- 問題: 記録映像から抽出した車載カメラ画像と、探したい被災事象（12種類）を入力し、人の最終確認が必要な画像を絞り込む。測っているのは残った枚数と、そこから換算した確認時間。
- 比べた条件: 枚数と時間の比較相手は、全5,035枚を人が目視する場合（1枚5秒の換算）。従来のVLMに何を渡して比べたか、12事象の一覧、見落とし率は記載なし。
- 原文: 「人による最終確認が必要な画像枚数を検索対象5,035枚から平均544枚へと約1/9に絞り込み」（https://jpn.nec.com/press/202610/20261014_01.html）
- 用途との違い: 車載画像から被災箇所を絞る作業は同じだが、過去の1災害の映像での自社検証で、見落とし率が示されず、別の災害や平常時の点検では測っていない。

**Q-Perturbation の画像検索実験（ECCV 2024、Flickr-30K / COCO など）（用途との一致: different）**

- 問題: 説明文を入力し、対になる1枚の画像を当てる（T2I）。1位で当たった割合（R@1）を、最大の物体が画像の10%未満の画像だけでも測る。
- 比べた条件: 同じ BLIP2 に対し、(1) そのまま、(2) 人手などで付けた物体の枠（Entities）を渡して特徴を強める、(3) 検出器が自動で出した枠を渡して強める。追加学習はしない。
- 原文: 「The proposed Q-Perturbation improves the retrieval performance of small objects」（https://arxiv.org/html/2407.12346）
- 用途との違い: 日常写真で説明文と対の1枚を当てる問題で、災害画像から該当する画像を漏れなく拾う作業ではない。

## 2. 市場

- 国内の社会インフラ向けITソリューション（矢野経済研究所。道路のほか鉄道・水関連・防災なども含む）: 2024年度 130億円（前年度比44.4%増）、2025年度見込 170億円（同30.8%増）（https://www.yano.co.jp/market_reports/C67107200）
- 国内の社会インフラIT全体（矢野経済研究所。大型の設備・システム更新を含み、画像の絞り込みよりはるかに広い）: 2024年度 7,028億円（前年度比5.5%増）（https://www.yano.co.jp/market_reports/C67107200）
- 世界のAI道路点検プラットフォーム（Next Move Strategy Consulting）: 2025年 6.8億ドル、2035年 38.5億ドル（2026年から年平均18.9%）（https://www.nextmsc.com/report/ai-road-inspection-platforms-market-at5147）
- 世界のAIによる道路インフラのデジタル点検（Stratistics MRC。LiDAR やセンサーも含む）: 2026年 24億ドル、2034年 96億ドル（年平均18.9%）（https://www.giiresearch.com/report/smrc2219902-ai-powered-road-infrastructure-digital-inspection.html）

世界市場の2つの数字は、含む範囲が違うため直接は比べられない。

研究がそのまま取れる市場は、車載映像をすでに集めていて、災害後や巡回後に大量の画像を人が見ている道路管理者に限られる。この範囲だけの市場規模の数字は見つからなかった。

## 3. 競合と実装例

- NEC「くるみえ for Cities」: 研究の発表元自身の車載映像サービス。公共機関51件、民間37件の実績がある。今回の技術が載れば、後発が研究を使って差をつける余地は小さい（載せる計画は未確認）。（https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0015.pdf）
- アーバンエックステクノロジーズ「RoadManager 損傷検知」「ドラレコ・ロードマネージャー」: 検出項目はポットホール、亀甲状ひび割れ、区画線など。研究の手法なら、言葉で事象を後から足せる可能性がある。ただし公共機関64件と24件の実績、一般車両8万台の映像網を持つ。（https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0007.pdf）
- NTTフィールドテクノ「Audin AI」: 標識・防護柵・照明灯の損傷も対象で、付属物への拡大はすでに一部で進んでいる。災害事象の後追加は資料に記載がない。（https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0022.pdf）
- エコモット（ポットホールAI検知・画像のクラウド管理）: 国の現場試行で検知率は約60%。検知率を上げる余地はあるが、NEC の発表には比べられる再現率がない。（https://www.cbr.mlit.go.jp/architecture/netis/matching/siryou/2609_01.pdf）
- 日立「災害検知AIシステム」: 高所カメラやドローンなどの映像が中心。車載画像を対象とする点は違うが、災害の把握という用途は重なる。（https://www.hitachi.co.jp/Prod/comp/app/disaster_detection/index.html）

補足:

- ドラレコ・ロードマネージャーの公共機関24件と一般車両8万台は https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0024.pdf による。アーバンエックスは2022年に4億円を調達した（https://thebridge.jp/2022/04/urbanx-tech-jpy400m-funding/）。
- NEC は2026年10月23日に、ライブカメラの映像から冠水などの災害の予兆をスコア化する VLM 技術も発表した。こちらも2027年度中の実用化を目指す（https://businessnetwork.jp/article/38114/）。
- 道路や河川の CCTV で、冠水や土砂災害を VLM に問う研究がある（https://www.jstage.jst.go.jp/article/jsceiii/6/3/6_77/_article/-char/ja）。車載画像の小さな対象を、切り出しと事例の提示で改善する研究もある（https://www.jstage.jst.go.jp/article/jsceiii/7/3/7_993/_article/-char/ja）。NEC の方法でなくても近いことは試されている。

### 参入の余地はあるか

- 余地を示す材料はある。出雲市は、AI の検出対象を倒木や道路附属物へ広げることを課題に挙げる（https://www.city.izumo.shimane.jp/www/contents/1750992348310/simple/houkoku10.pdf）。長野県ではドローン映像から被災箇所を AI で検知する実証が計画された（https://www.mlit.go.jp/sogoseisaku/kanminrenkei/content/001897291.pdf）。
- ただし出雲市の課題は、2023年8月から実証を共にした会社がいる中でのものである（https://www.city.izumo.shimane.jp/www/contents/1750992348310/simple/houkoku10.pdf）。新しい事業者でなければ解けないとは言えない。
- 能登半島地震では、国の TEC-FORCE 活動支援アプリに約21万枚の写真が登録された。中部地方整備局は、広報に使う写真を選ぶ手間を課題に挙げ、AI が被害の状況やキーワードで絞り込む機能の設計を進めている（https://www.cbr.mlit.go.jp/kikaku/2026kannai/pdf/re01_08.pdf）。大量の写真を絞る需要はあるが、国は自前のアプリに組み込む方向である。
- 「誰が、なぜ既存のものでは足りず、新規の事業者に払うのか」を示す出典は見つからなかった。

## 4. ビジネスモデル

- 自治体向けの年額サブスク: RoadManager 損傷検知（初年度104万円から、税別）（https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0007.pdf）
- 機器込みの期間定額: くるみえ for Cities（1か月60万円、6か月180万円、12か月240万円）（https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0015.pdf）
- 受託で構築し、運用費を継続して受け取る: 出雲市の道路パトロールDX（構築費374万円、6か月の運用費126.4万円）（https://www.city.izumo.shimane.jp/www/contents/1750992348310/simple/houkoku10.pdf）

- 払うのは自治体の道路管理部門か、維持管理を請け負う建設会社や建設コンサルタントになる。
- 粗利は、映像の処理費と、導入・問い合わせ対応の人件費で決まる。実際の粗利率を示す出典はない。
- 始めるなら、過去の災害画像で再現率を測る有償の検証、既存サービスへの部品提供、直接契約の順が現実的である。

## 5. 提供の形

- Webアプリ: 道路管理者が巡回車の映像を入れ、「倒木」「路肩の崩れ」などの言葉で候補画像を絞り、地図と帳票に出す
- API: 既存の道路点検サービスや建設コンサルタントのシステムに、言葉で検知項目を足す部品として組み込む
- オフライン端末: 通信が切れた被災地の事務所で、持ち帰った映像を手元のPCで絞り込む

## 6. 技術スタック

- 商用利用できる公開VLMと、画像・文の埋め込みモデル（利用条件はモデルごとに確認）
- 物体検出器と画像の分割・切り出し（NEC の公開コードは使わない）
- 動画からの画像抽出、GPS との照合、地図表示（PostGIS、MapLibre など）
- 人や車のナンバーのぼかし処理
- GPU クラウド、オフライン用のGPU搭載PC
- 事象ごとの再現率・見落としを測る評価用の画像セット

## 7. 規模の分類

small。公開 VLM と既存の車載カメラを使うソフトウェアで、専用の設備は要らない。ただし自治体への販売と評価用データの準備には時間がかかる。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 出雲市は、検出対象を倒木や道路附属物へ広げることを今後の課題に挙げる。能登半島地震では国の活動支援アプリに約21万枚の写真が登録され、広報用の選定に時間と労力を要するとされた（中部地方整備局、https://www.cbr.mlit.go.jp/kikaku/2026kannai/pdf/re01_08.pdf）。ただし、災害画像の確認に困って対価を払う顧客の数や予算は確認できていない。 | https://www.city.izumo.shimane.jp/www/contents/1750992348310/simple/houkoku10.pdf |
| 市場規模と成長 | △ | 国内の社会インフラ向けITソリューションは2024年度130億円で伸びているが、鉄道や水関連も含む。災害画像の絞り込みだけの規模は見つからなかった。 | https://www.yano.co.jp/market_reports/C67107200 |
| 競合と差別化 | × | 国交省の道路巡視の技術一覧には、AIでポットホールなどを検出する技術が多数並び、NEC 自身も51の公共機関の実績を持つ。事象を後から足せる点は違いになりうるが、既存事業者では足りず新規参入者に払う顧客を出典で示せなかった。 | https://www.mlit.go.jp/road/tech/pdf/gaiyou_dourojunshi.pdf |
| 技術の成熟度 | △ | TRL 4〜5 相当（筆者の目安）。過去の映像での自社検証の段階で、NEC の実用化目標は2027年度中。見落とし率は公表されていない。 | https://jpn.nec.com/press/202610/20261014_01.html |
| 必要な資金と期間 | ○ | 公開VLMを使う試作なら数人で始められる見込み（筆者の判断で、費用の出典はない）。災害画像の収集と評価には別に手間がかかる。 | なし（筆者の判断） |
| 規制・法務 | △ | 個人を識別できるカメラ画像の取得は個人情報の取り扱いになり、利用目的の特定などが要る（民間事業者向けの説明）。自治体から預かる場合の扱いは契約ごとに確認が要る。 | https://www.ppc.go.jp/all_faq_index/faq1-q1-13_ |
| 知財とライセンス | △ | ECCV 2024 の公開コードは研究目的限定で、商用利用を明示的に禁じている。別の方法で作る必要がある。NEC の関連特許の有無は確認できていない。 | https://raw.githubusercontent.com/NEC-N-SOGI/query-perturbation/main/LICENSE |
| 販売チャネル | △ | 自治体の入札や官民連携が中心。出雲市の例では、2023年8月からの実証を経て2025年6月の補正予算に至っており、時間がかかる。 | https://www.city.izumo.shimane.jp/www/contents/1750992348310/simple/houkoku10.pdf |
| 収益性 | △ | 競合の価格は年100万〜240万円程度。災害時だけの利用では継続課金になりにくく、平常時の点検に広げると既存製品と正面からぶつかる。 | https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0015.pdf |
| 主なリスクと打ち手 | △ | 最大のリスクは被害の見落とし。AIが除いた画像も抜き取りで確認し、事象ごとの再現率を先に測る必要がある。NEC の製品化で優位が消えるリスクは残る。 | https://jpn.nec.com/press/202610/20261014_01.html |

### 判定が変わる条件

- 事象ごとの再現率と見落としが公表され、既存製品や普通の VLM より良いと確かめられること。
- 検知項目の追加や災害画像の確認を条件にした自治体の調達が、複数見つかること。
- NEC から技術の利用許諾を受けられるか、権利に触れない方法で同等の結果を出せること。

## 使った出典

- https://jpn.nec.com/press/202610/20261014_01.html
- https://arxiv.org/html/2407.12346
- https://raw.githubusercontent.com/NEC-N-SOGI/query-perturbation/main/LICENSE
- https://www.city.izumo.shimane.jp/www/contents/1750992348310/simple/houkoku10.pdf
- https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0015.pdf
- https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0007.pdf
- https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0024.pdf
- https://www.mlit.go.jp/road/tech/pdf/catalog-zyunshi0022.pdf
- https://www.cbr.mlit.go.jp/architecture/netis/matching/siryou/2609_01.pdf
- https://www.mlit.go.jp/road/tech/pdf/gaiyou_dourojunshi.pdf
- https://www.hitachi.co.jp/Prod/comp/app/disaster_detection/index.html
- https://www.yano.co.jp/market_reports/C67107200
- https://it.impress.co.jp/articles/-/29188
- https://www.nextmsc.com/report/ai-road-inspection-platforms-market-at5147
- https://www.giiresearch.com/report/smrc2219902-ai-powered-road-infrastructure-digital-inspection.html
- https://businessnetwork.jp/article/38114/
- https://thebridge.jp/2022/04/urbanx-tech-jpy400m-funding/
- https://www.mlit.go.jp/sogoseisaku/kanminrenkei/content/001897291.pdf
- https://www.cbr.mlit.go.jp/kikaku/2026kannai/pdf/re01_08.pdf
- https://www.jstage.jst.go.jp/article/jsceiii/6/3/6_77/_article/-char/ja
- https://www.jstage.jst.go.jp/article/jsceiii/7/3/7_993/_article/-char/ja
- https://www.ppc.go.jp/all_faq_index/faq1-q1-13_
