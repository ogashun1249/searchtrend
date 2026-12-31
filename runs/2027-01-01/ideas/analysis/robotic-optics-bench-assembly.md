# 光学実験台を自動で組み立て・調整・復旧するロボット

判定: **no-go** / 規模: small

実験台を組み立て、調整し、崩れても直すロボットの技術は新しく、同じ製品も見つからなかった。しかし実証は1つの研究室の限られた光学系で、人の作業との比較がない。予算のある顧客は調整済みモジュールや量産用の自動機を買っており、組み替えの多い研究室が継続して払う単価と需要を出典で示せないため no-go とする。

## 1. 研究の中身
MIT の Seou Choi、Sachin Vaidya、Marin Soljačić らの研究。Nokia Bell Labs とアリゾナ州立大学の研究者も加わる。IROS 2026 に採択された（https://arxiv.org/html/2603.21496）。

- 新しい点: 自由空間の光学系（部品を台に並べて光を通す装置）について、部品を置く、角度を合わせる、崩れたら直す、を1つの装置でつないだ。既存の自動化の多くは、組み立て済みの系で少数の軸を動かすものだった（https://arxiv.org/html/2603.21496）。
- 同じチームの前の研究は、マイケルソン干渉計などの簡単な系の組み立てまでだった（https://arxiv.org/html/2505.17985、https://arxiv.org/html/2603.21496）。
- 仕組み: 7軸アーム（カタログ精度±0.1mm）、カメラ3系統、マーカーと磁石の付いた3Dプリント製ホルダー、調整ねじを回す無線工具（https://arxiv.org/html/2603.21496）。
- 結果: 50回の操作を30分以内で行い、レーザー共振器を完成させた（https://news.mit.edu/2026/robotic-lab-runs-optics-experiments-on-demand-0917）。部品の配置精度はレンズで±0.074mm、出力側の鏡で±0.28mm（https://arxiv.org/html/2603.21496）。
- 続報: 同じチームが2026年9月に、遠隔操作と配置の履歴管理を加えた PICO を発表した（https://arxiv.org/html/2609.16413）。
- ライセンス: GitHub は MIT ライセンス。確認できた範囲では動画と説明が中心で、制御コードは確かめられなかった（https://github.com/seouchoikr/AutomateOptics）。論文は arXiv の非独占ライセンスで、文章や図の再利用は別に許可が要る。
- 特許: MIT の技術移転部門に「Automated Robotic System for the Assembly, Fine-Alignment, and Characterization of Optical Setups」というページがあったことが検索結果に残る。現在は一覧へ転送され、中身を読めなかった（https://tlo.mit.edu/industry-entrepreneurs/available-technologies/automated-robotic-system-assembly-fine-alignment-and）。権利の状況は不明。

### 評価実験の中身
**1. 卓上レーザー共振器の自動組み立てと、崩した後の復旧（IROS 2026 論文）**

- 問題: 人が決めた配置図と、台の上にばらばらに置いた10個の光学部品を与え、レーザーが発振する状態まで組み立てて調整する。復旧の試験では、崩した共振器を与え、レーザーの信号が戻るかと、かかった時間を測る。
- 比べた条件: 復旧は2条件。(1) レンズを約1cm動かす: 10回中10回復旧、平均2.83分。(2) 鏡の調整ねじ4本を30〜60度の範囲で無作為に回す: 10回中9回復旧、平均3.05分。比べた相手は、同じ装置が最初に組み立てた時の該当工程の時間（2.6分と2.83分）。人の作業や、電動の鏡ホルダーだけの構成とは比べていない。
- 原文: "The system restored the laser signal in all trials (100% success)"（https://arxiv.org/html/2603.21496）
- 用途との一致: partial。用途は多様な光学系の組み替えの代行だが、実証は1つの研究室の1種類の共振器だけで、配置図の作成と部品のホルダーへの取り付けは人が行い、人との時間・費用の比較がない。

**2. PICO による実験配置の保存と復元（arXiv 2609.16413、2026年9月）**

- 問題: 保存した実験配置の履歴から戻したい状態を指定し、ロボットが実物の部品をその配置に戻す。成功したかと、最初から組み直す場合に対する所要時間の割合を測る。
- 比べた条件: 同じ装置で、履歴から差分だけ戻す方法と、最初の状態から組み直す方法を比べた。5実験・15回の復元がすべて成功。所要時間は組み直しの11.9〜27.8%（戻す距離の比で3群、各5回）。同じ実験・同じ部品の組での比較。
- 原文: "The system successfully completed all five experiments and all 15 restoration operations without execution failure or manual intervention."（https://arxiv.org/html/2609.16413）
- 用途との一致: partial。組み替えの代行という作業は近いが、1つの実験系でレンズなどを替えた範囲で、比較の相手は人ではなく同じロボットの組み直しである。

どちらの実験も、人が作業した場合より速い、安いとは示していない。「数日から数か月」は研究者の説明であり、実験で比べた値ではない。

## 2. 市場
| 数字 | 範囲 | 出典 |
|---|---|---|
| 光産業の国内生産額 6兆1,069億円（2025年度見込み、前年度比+2.5%） | 日本の光産業全体。テレビや太陽電池も含み、本件の市場ではない | https://www.oitda.or.jp/report/data/file/prdct25-01.pdf |
| センシング・計測分野の全出荷額 5,019億円（2025年度見込み、+6.1%） | 光センシング機器と光通信用測定器。光学実験台は区分にない | https://www.oitda.or.jp/report/data/file/prdct25-01.pdf |
| 1.77億ドル（2024年）→ 2.51億ドル（2032年）、年平均5.2% | 光学アライメント装置の世界市場。半導体・航空宇宙などの産業用が中心（Intel Market Research） | https://www.intelmarketresearch.com/optical-alignment-system-market-6434 |
| 7.54億ドル（2024年）→ 13.30億ドル（2031年）、年平均8.7% | アクティブアライメント装置の世界市場。レンズと撮像素子の量産調整（Intel Market Research） | https://www.intelmarketresearch.com/active-alignment-equipment-market-10041 |
| 8.78億ドル（2025年）→ 14.65億ドル（2032年）、年平均7.58% | アクティブアライメント機器の世界市場（360iResearch）。説明文に自動車整備用の機器が混じり、範囲がはっきりしない | https://www.gii.co.jp/report/ires1611981-active-alignment-equipment-market-aa-by-product.html |
| 25.0億ドル（2025年）→ 35.0億ドル（2031年）、2026〜2031年の年平均5.76% | 研究室用ロボットの世界市場。分注や検体搬送が中心で、光学実験ではない（Mordor Intelligence） | https://www.mordorintelligence.com/industry-reports/laboratory-robotics-market |

調査会社の数字は対象の範囲が違うため、足したり平均したりできない。

この研究がそのまま取れる市場は、「自由空間の光学系を頻繁に組み替え、専任の担当者を置けない研究開発部門」に限られる。配置を変えない装置は電動ホルダーで、量産は専用機で足りる。この範囲の規模を示す統計は見つからなかった。

国の動きとして、文部科学省の資料は自動・自律実験環境の構築と、オートメーション／クラウドラボを5年で少なくとも3拠点程度という目標を載せる（https://www.mext.go.jp/content/20261113-mxt_jyohoka01-000053200_8.pdf）。採択例の分子科学研究所の事業は、化学・材料・生命科学が対象である（https://www.mext.go.jp/content/20260609-mxt_gakkikan-000050344_02.pdf）。光学実験台を買う予算があるとは確かめられなかった。

## 3. 競合と実装例
- **MIT の研究チーム自身（PICO）**: 同じ技術の開発元で、遠隔利用のソフトまで論文で示している。後から入る側は、技術では差をつけにくい（https://arxiv.org/html/2609.16413）
- **Monarch Quantum（米）**: 数百の光学部品を工場で調整済みの一体型モジュールにまとめる。2026年3月に5,500万ドルを調達、顧客契約は6,000万ドル超。実験台の調整を速くするのではなく、なくす方向の代替。本研究は配置を何度も変える実験に向く（https://thequantuminsider.com/2026/03/31/monarch-quantum-surpasses-100-million-in-capital-and-contracts-with-55-million-growth-round-to-scale-quantum-photonics-infrastructure/）
- **ficonTEC（独、RoboTechnik 傘下）**: 光部品の調整・接合・検査の自動機を世界で1,200台超納入。量産の決まった工程向けで、本研究は台の上の配置そのものを組み替える（https://inforcapital.com/news/robotechnik-acquires-german-photonics-equipment-maker-ficontec/）
- **Newport の電動ミラーホルダー**: 1台1,985ドル、4軸の制御キット1,455ドル（掲載価格）。鏡の角度調整だけなら既製品で足りる。本研究は部品の配置と交換もロボットが行う（https://www.newport.com/p/8816-8）
- **KUGE の PLC 自動調芯装置（日本）**: 光導波路と光ファイバーの調芯・固定の専用機。自由空間の実験系の組み立ては対象外（https://mono.ipros.com/product/detail/385856001）
- **Havuja Solutions（フィンランド）**: 光部品の量産検査装置。2026年12月に300万ユーロを調達、2026年の売上は100万ユーロ超。資金と売上が付いているのは実験台ではなく量産検査の側（https://arcticstartup.com/havuja-solutions-raises-e3m/）

**参入の余地の検討**: 組み立てから復旧まで行う製品は、英語と日本語の検索では見つからなかった。技術の空白はある。ただし、空白を埋めれば買う人がいることは別に確かめる必要がある。

- 量子企業: Monarch Quantum は顧客契約が6,000万ドルを超える（https://thequantuminsider.com/2026/03/31/monarch-quantum-surpasses-100-million-in-capital-and-contracts-with-55-million-growth-round-to-scale-quantum-photonics-infrastructure/）。売っているのは工場で調整済みのモジュールである（https://thequantuminsider.com/2026/01/07/monarch-quantum-launches-integrated-photonics/）。
- 量産メーカー: ficonTEC などの専用機がある（https://inforcapital.com/news/robotechnik-acquires-german-photonics-equipment-maker-ficontec/）。
- 大学の研究室: 組み替えは多いが、遠隔ラボの高い利用料を払いにくいことが生命科学で報告されている（https://irispublishers.com/ojrat/fulltext/barriers-to-academic-use-of-commercial-cloud-labs.ID.000511.php）。
- 卓上光学系の調整に困った量子計算機の会社の例では、調整用の顕微鏡を借りて1週間以内に改善した（https://laserfocusworld.com/optics/article/55241989/optical-perspectives-group-llc-tabletop-optical-alignment-a-nightmare-for-qed-scientists-with-a-solution）。ロボットでなくても解決した例である。

「誰が、なぜ既存のものでは足りず、いくら払うのか」を出典つきで言い切れなかった。

## 4. ビジネスモデル
- **遠隔ラボの定額利用**: Emerald Cloud Lab（生命科学）。2022年の論文によると月2.5万ドル・最低1年（https://irispublishers.com/ojrat/fulltext/barriers-to-academic-use-of-commercial-cloud-labs.ID.000511.php）
- **手法の自動化を請け負い、その後は月額**: Strateos（生命科学）。同じ論文によると手法の自動化に約1万〜1.5万ドル、その後は月約1万ドル・最低1年（https://irispublishers.com/ojrat/fulltext/barriers-to-academic-use-of-commercial-cloud-labs.ID.000511.php）
- **専用機の販売と保守**: ficonTEC（光部品の自動組立・検査装置）（https://inforcapital.com/news/robotechnik-acquires-german-photonics-equipment-maker-ficontec/）

- 払う人: 企業の光学系の研究開発部門か、大学の共用施設。適正な単価は出典で確かめられなかった。
- 粗利: 装置販売は部品と設置の費用が重い。遠隔ラボは稼働率で決まる。どちらも見積もりの根拠になる実績がない。
- 立ち上げの順番（進める場合）: 1種類の測定に絞った受託 → 同じ顧客への実験台の設置 → 遠隔利用の月額。

## 5. 提供の形
1. 研究室の光学定盤に後付けするロボット実験台（アーム、カメラ、部品ホルダー、調整工具、制御ソフト）。研究者が夜間の組み替えと再調整を任せる
2. 自社の実験室に置いた実験台を Web 画面と API で貸す遠隔光学ラボ。装置を持たない材料・部品メーカーが測定を依頼する
3. 既存の電動ミラーホルダーにつなぎ、ずれの監視と再調整だけを行うソフト。長時間の測定をする研究室が使う

## 6. 技術スタック
- 7軸の協働ロボットアーム（論文は UFACTORY xArm7）
- 上方の4Kステレオカメラ、手先の LiDAR カメラ、ビーム検出カメラ
- ArUco マーカーと磁石台座の付いた3Dプリント製ホルダー
- Arduino Nano を使った無線の調整工具
- ニュートン法に基づく位置補正とベイズ最適化による角度調整
- MuJoCo のデジタルツインと、配置の履歴を管理するソフト（PICO の構成）
- 装置の横に置く制御用PC、遠隔操作の Web 画面と API

構成の出典: https://arxiv.org/html/2603.21496、https://arxiv.org/html/2609.16413

## 7. 規模の分類
small。工場や専用チップは要らず、アームは10,449ドルで売られ（https://top3dshop.com/product/ufactory-xarm-7-robotic-arm）、残りも市販部品と3Dプリントが中心なので、試作機は数人で作れる規模とみる。これは当方の判断で、総費用の出典はない。多様な部品への対応と全国の設置・保守まで広げると、必要な資金は大きくなる。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | MIT の研究者は、手作業の準備に数日から数か月かかることがあると述べる。ただし開発者自身の説明で、費用や頻度を測った第三者の調査は見つからなかった。量子計算機の会社が卓上光学系の調整に困った例はあるが、書いたのは調整器具の会社で、器具を貸して1週間以内に改善したという内容である | https://news.mit.edu/2026/robotic-lab-runs-optics-experiments-on-demand-0917 |
| 市場規模と成長 | △ | 周辺の装置市場は成長の見込みだが、どれも量産装置か生命科学向けの数字。組み替えの多い光学実験の自動化だけを測った数字は見つからなかった | https://www.intelmarketresearch.com/optical-alignment-system-market-6434 |
| 競合と差別化 | △ | 組み立てから復旧まで行う製品は見つからず、技術の新しさはある。一方、角度調整は既製の電動ホルダー、量産は ficonTEC、量子向けは一体型モジュールが受け持ち、残る顧客が買う証拠を示せない | https://thequantuminsider.com/2026/01/07/monarch-quantum-launches-integrated-photonics/ |
| 技術の成熟度 | △ | TRL 4 程度（研究室での実証、当方の目安）。復旧は各条件10回で、長期の連続運転や他の研究室での再現は論文に示されていない。配置図と部品の取り付けは人が行う | https://arxiv.org/html/2603.21496 |
| 必要な資金と期間 | △ | アームは販売店の掲載価格で10,449ドルと、試作の部品は高価ではない。レーザー実験室、部品の品ぞろえ、設置と保守を含む製品化の費用は出典で確かめられなかった | https://top3dshop.com/product/ufactory-xarm-7-robotic-arm |
| 規制・法務 | △ | ロボットは定格出力80W以下でもリスクアセスメントの結果によっては柵が要る。レーザーは厚生労働省の対策要綱があり、強い機器では管理区域などの措置が要る。どちらも対応できるが、導入先ごとに手間がかかる | https://www.mhlw.go.jp/new-info/kobetu/roudou/gyousei/anzen/dl/180320-7.pdf |
| 知財とライセンス | △ | GitHub は MIT ライセンスだが、確認できた範囲では動画と説明が中心で、制御コードは確かめられなかった。MIT の技術移転部門に同じ趣旨の技術のページがあったことが検索結果に残るが、現在は一覧へ転送され、特許の番号・権利範囲・許諾状況は不明 | https://github.com/seouchoikr/AutomateOptics |
| 販売チャネル | △ | 光学機器の商社や装置メーカー経由が考えられるが、この製品を扱う例は確かめられなかった。文部科学省は自動・自律実験の環境づくりを掲げるが、確認できた事例は化学・材料・生命科学が中心 | https://www.mext.go.jp/content/20261113-mxt_jyohoka01-000053200_8.pdf |
| 収益性 | × | 光学実験の自動化に継続して払う顧客と単価を示す出典がない。生命科学の遠隔ラボでも年30万ドルからの費用が大学研究室の壁とされた（2022年）。予算のある量子企業の支払いは、調整済みモジュールに向かっている | https://irispublishers.com/ojrat/fulltext/barriers-to-academic-use-of-commercial-cloud-labs.ID.000511.php |
| 主なリスクと打ち手 | △ | 主なリスクは、需要が大学の少額予算に限られること、開発元が先に製品化すること、対応できる部品が増えないこと。打ち手は、有償の試験導入を先に取る、MIT に許諾を確認する、用途を1つの測定に絞る | — |

レーザーの対策要綱: https://anzeninfo.mhlw.go.jp/horei/hor1-46/hor1-46-9-1-3.html

### 判定を見直す条件
- 企業の研究開発部門から、有償の試験導入の約束が取れる。
- 人の作業と比べた時間と費用の結果が、複数の光学系で出る。
- MIT の特許の範囲と許諾の条件が分かる。

## 出典
- https://news.mit.edu/2026/robotic-lab-runs-optics-experiments-on-demand-0917
- https://arxiv.org/html/2603.21496
- https://arxiv.org/html/2609.16413
- https://arxiv.org/html/2505.17985
- https://github.com/seouchoikr/AutomateOptics
- https://tlo.mit.edu/industry-entrepreneurs/available-technologies/automated-robotic-system-assembly-fine-alignment-and
- https://www.oitda.or.jp/report/data/file/prdct25-01.pdf
- https://www.intelmarketresearch.com/optical-alignment-system-market-6434
- https://www.intelmarketresearch.com/active-alignment-equipment-market-10041
- https://www.gii.co.jp/report/ires1611981-active-alignment-equipment-market-aa-by-product.html
- https://www.mordorintelligence.com/industry-reports/laboratory-robotics-market
- https://thequantuminsider.com/2026/01/07/monarch-quantum-launches-integrated-photonics/
- https://thequantuminsider.com/2026/03/31/monarch-quantum-surpasses-100-million-in-capital-and-contracts-with-55-million-growth-round-to-scale-quantum-photonics-infrastructure/
- https://inforcapital.com/news/robotechnik-acquires-german-photonics-equipment-maker-ficontec/
- https://www.newport.com/p/8816-8
- https://mono.ipros.com/product/detail/385856001
- https://arcticstartup.com/havuja-solutions-raises-e3m/
- https://irispublishers.com/ojrat/fulltext/barriers-to-academic-use-of-commercial-cloud-labs.ID.000511.php
- https://top3dshop.com/product/ufactory-xarm-7-robotic-arm
- https://laserfocusworld.com/optics/article/55241989/optical-perspectives-group-llc-tabletop-optical-alignment-a-nightmare-for-qed-scientists-with-a-solution
- https://www.mext.go.jp/content/20261113-mxt_jyohoka01-000053200_8.pdf
- https://www.mext.go.jp/content/20260609-mxt_gakkikan-000050344_02.pdf
- https://www.mhlw.go.jp/new-info/kobetu/roudou/gyousei/anzen/dl/180320-7.pdf
- https://anzeninfo.mhlw.go.jp/horei/hor1-46/hor1-46-9-1-3.html
