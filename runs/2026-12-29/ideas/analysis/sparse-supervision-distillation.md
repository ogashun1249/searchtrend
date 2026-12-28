# 1〜2トークンだけの教師評価による蒸留（sparse OPD）の事業化検討

- 判定: no-go
- 規模: small
- 理由: この研究で直接減るのは学習時の出力層のロジットのメモリで、学習費用の大半を占める生徒モデルの文章生成は減らないと論文自身が書いている。メモリの削減は無料の TRL が全トークンを使ったまま行っており、トークンを絞る先行研究 TIP も実装を公開済みで、この手法でしか満たせない顧客と用途を具体的に言えない。効果の確認も競技数学と競技型のコード問題に限られ、業務データでの根拠が無いため no-go とする。
- 調査日: 2026-12-28

## 1. 研究の中身

Amazon と Duke University の研究者が、on-policy 蒸留（生徒モデルが書いた文章を教師モデルが1トークンずつ評価する学習）で、評価を1出力につき1〜2トークンだけ残しても推論力が伸びると報告した。論文の初版は2026年9月3日（https://arxiv.org/html/2609.04565）、解説ブログは2026年12月21日（https://www.amazon.science/blog/extremely-sparse-supervision-in-llm-post-training）。

- 新しい点: 学習に使うトークンを全体の約0.05%まで減らしても、多くの場合に全トークンの学習と同等以上だった（https://arxiv.org/html/2609.04565）。
- 主な数値: 生徒 Qwen3-8B、教師 Qwen3-4B-Instruct-2507 の組で、3つの数学データの平均正答率（avg@8）は、学習前19.3%、教師46.8%、全トークン47.5%、2トークン（minmaxtok）49.3%。無作為の1トークンでは29.9%（https://arxiv.org/html/2609.04565 の表5）。
- 全勝ではない: 論文は、9組すべてで同等（2組）か上回る（7組）選び方が見つかったとする。ただし、最も良い選び方は組によって違う。Qwen3-1.7B-Base と GRPO 5エポックの教師の組では、表9の6通りの最高が平均5.8%で、全トークンの7.5%を下回った（https://arxiv.org/html/2609.04565）。
- 減るもの: 学習時に保持する出力層のロジットが [B,T,V] から [B,V] に縮む。論文にもブログにも、何 GB 減ったかの実測値は無い（https://arxiv.org/html/2609.04565 の付録B.1）。
- 減らないもの: 生徒が書く文章の量は全トークンの学習と同じで、論文はこれが計算費用と学習時間の大半を占めると書いている（https://arxiv.org/html/2609.04565）。
- 限界: Gemma 3、Gemma 4、Mistral 3 では、土台になる全トークンの蒸留自体が生徒を改善しなかった。著者は、事前の SFT を行わなかったことを理由の候補に挙げる（https://arxiv.org/html/2609.04565）。
- 権利: 論文は arXiv の非独占ライセンス。この論文の実装の公開先と関連特許は確認できなかった。教師に使われた Qwen3-30B-A3B-Instruct-2507 は Apache 2.0（https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507/raw/main/README.md）。

### 評価実験の中身

1. **数学推論での蒸留（9通りの教師・生徒の組、AIME 2024/2025、HMMT Feb 2025）**
   - 問題: 競技数学の問題文を入力し、最終の答えを出す。DAPO-Math-17K で学習し、正答率（avg@8、pass@k）を測る。
   - 比べた条件: 生徒が書いた解答のうち、教師の評価を学習に使うトークンだけを変えた。全トークン（plain OPD）、無作為の1個、報酬が最大の1個、最小の1個、最大と最小の2個、無作為の0.1%、両端の計0.1%。生徒が書く解答の本数は条件間で同じ。
   - 原文: "the sparse OPD still requires the same number of on-policy rollouts as the plain OPD, which dominates the overall computational cost and training time"（https://arxiv.org/html/2609.04565）
   - 用途との一致: different。競技数学の正答率であり、業務文書の判定や社内問い合わせへの回答は測っていない。日本語のデータも無い。

2. **コード推論での蒸留（LiveCodeBench v6、Eurus-RL-Code の検証用データ）**
   - 問題: プログラミング問題の文を入力し、問題を解く Python コードを書く。各データ50問で pass@k を測る。
   - 比べた条件: 数学と同じく、教師の評価を使うトークンの選び方だけを変えた。教師と生徒の組は Qwen3-30B-A3B から 4B、Qwen3-4B から 8B の2通り。
   - 原文: "From each evaluation dataset, we randomly sample 50 prompts to reduce computational cost"（https://arxiv.org/html/2609.04565）
   - 用途との一致: different。自己完結した問題を解く課題で、想定する業務向けの小型モデル（文書判定や問い合わせ対応）とは作業が違う。

想定した用途は、社内の文書判定や問い合わせ対応を小型モデルに任せることである。2件とも作業が違うため、go の根拠には使わない。

## 2. 市場

- 2025年 9.3億米ドル、2032年 54.5億米ドルの予測、CAGR 28.7%。世界の小型言語モデル市場（MarketsandMarkets）。学習・調整サービスと個別開発を含む。同じページの説明文には2024年・2030年という別の年の組もあり、本文の値を採った（https://www.marketsandmarkets.com/PressReleases/small-language-model.asp）。
- 2025年 10.5億米ドル、2026年 13.7億米ドル、2031年 48.4億米ドルの予測、CAGR 28.71%。世界の小型言語モデル市場（Mordor Intelligence）。フレームワークとサービス（https://www.mordorintelligence.com/industry-reports/small-language-models-slms-market）。
- 2025年 約4,745億円、2029年 約3兆2,739億円の予測、CAGR 約62%。国内の生成AI市場全体（IDC）。蒸留や小型モデルだけの数字ではない（https://www.idc.com/resource-center/blog/private-ai-and-data-sovereignty/）。
- 需要の背景: 生成AIを積極的に、または領域を限定して活用する方針の日本企業は68.9%（2025年度調査、https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html）。生成AIを活用している国内企業は43.4%（2025年、矢野経済研究所、https://it.impress.co.jp/articles/-/28772）。
- 逆風: 国内の生成AI関連ソフトウェア支出のうちオンプレミスは2024年でおよそ27%、2029年には22%へ下がる予測。支出額自体は伸びる（https://www.idc.com/resource-center/blog/private-ai-and-data-sovereignty/）。

この研究が取れる市場（SAM）は、「自前の GPU で on-policy 蒸留を行い、ロジットのメモリが足りずに困っている組織」に絞られる。規模を示す統計は見つからなかった。

## 3. 競合と実装例

- **Hugging Face TRL DistillationTrainer（無料）**: 全トークンの教師分布を使ったまま、計算を分割してピークのメモリを抑える。今回の手法のメモリ面の利点と重なる（https://raw.githubusercontent.com/huggingface/trl/main/docs/source/distillation_trainer.md）。
- **OPSD_OnPolicyDistillation / TIP（公開実装）**: 2026年4月の先行研究。トークンを50%に絞りピークメモリを最大47%減らした。今回の研究は1〜2個まで減らせると示したが、メモリの実測値は無い（https://raw.githubusercontent.com/HJSang/OPSD_OnPolicyDistillation/main/README.md）。
- **Fireworks AI Training API**: 蒸留と自作の学習ループに対応し、顧客が自分でこの選び方を書ける余地がある。差は環境の場所と伴走だけになる（https://docs.fireworks.ai/fine-tuning/training-api/introduction.md）。
- **Thinking Machines Tinker**: on-policy 蒸留の手順を公開している。1〜2トークンに絞る手順の記載は確認していない（https://tinker-docs.thinkingmachines.ai/cookbook/recipes/distillation/）。
- **Amazon Bedrock Model Distillation**: 教師の応答で生徒を追加学習する管理サービス。on-policy のトークン選択とは方式が違う（https://docs.aws.amazon.com/bedrock/latest/userguide/model-distillation.html）。
- **麻布技術研究所 Model Studio（国内、2026年12月1日ベータ版）**: 業務ルールに沿ったデータ作成から LoRA / QLoRA 学習、評価までを提供。顧客が困るデータと評価の部分を扱っており、今回の研究はそこを改善しない（https://prtimes.jp/main/html/rd/p/000000005.000188416.html）。
- **AI inside カスタマイズSLM（国内、2024年発表）**: 企業データを追加学習した専用モデルを、オンプレミス用の機器と合わせて提供。閉じた環境という提供形態だけでは差がつかない（https://it.impress.co.jp/articles/-/26716）。

### 参入の余地をどう判断したか

既存品があることだけを理由にはしていない。次の3点を確かめた結果、この研究ならではの余地を言えなかった。

1. **メモリの節約は既に無料で手に入る。** TRL は語彙への射影と損失を分割して計算し、ピークのメモリが「語彙×系列長」に比例しないようにしている（https://raw.githubusercontent.com/huggingface/trl/main/docs/source/distillation_trainer.md）。TIP はトークンの絞り込みでピークメモリを最大58%減らしたと報告し（https://arxiv.org/html/2604.14084v1）、実装も公開している（https://raw.githubusercontent.com/HJSang/OPSD_OnPolicyDistillation/main/README.md）。
2. **費用の大半には効かない。** 文章生成を短くする別の研究は、学習効率を最大5.79倍にしたと報告する（https://arxiv.org/abs/2605.31490）。費用を下げたい顧客には、こちらの方向の方が直接効く。
3. **国内の閉じた環境向けという切り口は、この研究と関係なく成り立つ。** 国内では麻布技術研究所（https://prtimes.jp/main/html/rd/p/000000005.000188416.html）や AI inside（https://it.impress.co.jp/articles/-/26716）が、企業データによる小型モデルづくりを提供している。オンプレミス利用で挙げられている課題は、モデルの種類の制約、前処理、運用保守の費用である（https://www.itmedia.co.jp/enterprise/articles/2603/19/news011.html）。

## 4. ビジネスモデル

- 学習 API の従量課金: Fireworks AI（トークン課金、専有は1 GPU 時間 8ドルから）（https://fireworks.ai/pricing）。
- 伴走型の個別契約: Fireworks Labs（評価の設計から本番まで、案件ごとの見積もり）（https://fireworks.ai/pricing）。
- 専用モデルと機器の組み合わせ販売: AI inside カスタマイズSLM と AI inside Cube Pro（https://it.impress.co.jp/articles/-/26716）。

検討した形は、社外にデータを出せない企業から初期の構築費と月額の保守費を受け取る受託＋ツールである。粗利は、評価データづくりと再学習の手順を使い回すことで出す。順番は、1社での有償検証、手順のツール化、保守契約になる。

ただし、効率化そのものの値段は小さい。論文の1実験は GPU 8基で5〜10時間（https://arxiv.org/html/2609.04565）、つまり40〜80 GPU 時間である。1 GPU 時間8ドル（https://fireworks.ai/pricing）なら320〜640ドルになる（筆者の計算。GPU の種類の差は無視）。節約できるのはその一部で、顧客が払う理由になりにくい。

## 5. 提供の形

- 受託＋学習ツール: 社外にデータを出せない企業の情報システム部門が、社内の GPU サーバーで業務用の小型モデルを作る場面（検討した主案）。
- 既存の学習ライブラリへのプラグイン: 機械学習の技術者が TRL や verl の損失計算にトークン選択を足す場面。数十行規模と見込まれ、有料化は難しい（筆者の見立て）。
- マネージド学習 API: GPU を持たない開発会社が使う場面。既存の海外サービスと直接ぶつかる。

## 6. 技術スタック

- PyTorch
- verl 0.8.0 以降（論文の学習環境）または Hugging Face TRL
- vLLM（教師の対数確率の計算と生徒の文章生成）
- Qwen3 1.7B / 4B / 8B（生徒）、Qwen3-4B / 30B-A3B-Instruct-2507（教師）
- A100 または H100 を8基（論文の構成）
- 業務データでの評価セットと、全トークン学習との比較

## 7. 規模の分類

small。論文の1実験は GPU 8基で5〜10時間で終わり（https://arxiv.org/html/2609.04565）、専用の設備や大規模なデータは要らない。数人で検証できる。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 閉じた環境で使うモデルの種類の制約、データの前処理、運用保守の費用は課題として語られている。学習時のロジットのメモリ不足に費用を払う顧客の証拠は見つからなかった | https://www.itmedia.co.jp/enterprise/articles/2603/19/news011.html |
| 市場規模と成長 | ○ | 小型言語モデルの世界市場は2社とも年28%台の成長予測。ただし蒸留の効率化だけの規模は不明 | https://www.mordorintelligence.com/industry-reports/small-language-models-slms-market |
| 競合と差別化 | × | 既存品があるからではなく、研究が足す価値を特定できないため。メモリは TRL の分割計算と TIP の公開実装で既に減らせ、国内の閉じた環境向けの需要に応える差別化は、この研究を使わなくても成り立つ | https://raw.githubusercontent.com/huggingface/trl/main/docs/source/distillation_trainer.md |
| 技術の成熟度 | △ | TRL 3〜4 相当（筆者の見立て）。Qwen3 では一貫したが、Llama では一部の選び方しか効かず、Gemma 3 / Gemma 4 / Mistral 3 では土台の全トークン蒸留自体が改善しなかった | https://arxiv.org/html/2609.04565 |
| 必要な資金と期間 | ○ | 1実験は GPU 8基で5〜10時間。検証は小さな費用で始められる | https://arxiv.org/html/2609.04565 |
| 規制・法務 | △ | 個人データを学習に使う場合は利用目的と同意、委託の範囲の確認が要る。個人情報保護委員会は、同意なく入力した個人データが応答以外の目的で扱われると違反の可能性があるとしている | https://www.ppc.go.jp/files/pdf/230602_alert_generative_AI_service.pdf |
| 知財とライセンス | △ | Qwen3-30B-A3B-Instruct-2507 は Apache 2.0。Llama 3.3 は出力で学習したモデルの配布にも表示や名称の条件が付く。この論文の実装と特許は確認できなかった | https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_3/LICENSE |
| 販売チャネル | △ | 国内の SI や GPU サーバーの販売会社経由が考えられるが、協業先や顧客の声は確認していない | なし（未確認） |
| 収益性 | × | 論文の1実験は40〜80 GPU 時間で、1 GPU 時間8ドルなら320〜640ドル（筆者の計算、GPU の種類の差は無視）。文章生成が費用の大半のため節約額はその一部にとどまり、効率化だけでは単価が立たない | https://fireworks.ai/pricing |
| 主なリスクと打ち手 | △ | 業務データで効かない、モデルを替えると効かない、既存ライブラリに取り込まれる、の3つ。業務データで全トークン学習と比べ、差が出るまで製品化しないことが打ち手 | https://arxiv.org/html/2609.04565 |

### 見直す条件

次のどれかが示されれば、再検討する価値がある。

- 日本語の業務データで、全トークンの学習と TIP を同じ条件で上回る結果。
- 分割計算を使った全トークンの学習と比べた、メモリと学習時間の実測値。
- 著者が今後の課題に挙げる、教師の内部の確率を見ずに重要なトークンを選ぶ方法、または語彙の違うモデル間での蒸留の実証。

事業としては見送るが、小さなモデルで全トークンと2トークンの学習を比べる「試してみた」記事の題材にはなり得る。

## 出典

- https://www.amazon.science/blog/extremely-sparse-supervision-in-llm-post-training
- https://arxiv.org/html/2609.04565
- https://arxiv.org/html/2604.14084v1
- https://raw.githubusercontent.com/HJSang/OPSD_OnPolicyDistillation/main/README.md
- https://raw.githubusercontent.com/huggingface/trl/main/docs/source/distillation_trainer.md
- https://raw.githubusercontent.com/huggingface/trl/main/README.md
- https://verl.readthedocs.io/en/latest/_sources/algo/opd.md.txt
- https://arxiv.org/abs/2605.31490
- https://fireworks.ai/pricing
- https://docs.fireworks.ai/fine-tuning/training-api/introduction.md
- https://tinker-docs.thinkingmachines.ai/cookbook/recipes/distillation/
- https://www.thinkingmachines.ai/blog/on-policy-distillation/
- https://www.beam.cloud/blog/tinker-model-pricing
- https://docs.aws.amazon.com/bedrock/latest/userguide/model-distillation.html
- https://prtimes.jp/main/html/rd/p/000000005.000188416.html
- https://it.impress.co.jp/articles/-/26716
- https://www.marketsandmarkets.com/PressReleases/small-language-model.asp
- https://www.mordorintelligence.com/industry-reports/small-language-models-slms-market
- https://www.idc.com/resource-center/blog/private-ai-and-data-sovereignty/
- https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html
- https://it.impress.co.jp/articles/-/28772
- https://www.itmedia.co.jp/enterprise/articles/2603/19/news011.html
- https://www.ppc.go.jp/files/pdf/230602_alert_generative_AI_service.pdf
- https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_3/LICENSE
- https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507/raw/main/README.md
