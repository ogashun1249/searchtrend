# 模擬の生徒で AI チューターを公開前に試すサービス

判定: **no-go** / 規模: small

実在の生徒が指導後にどう変わるかを当てられる、という製品の核がまだ示されていない。論文の「指導への反応性」は、あらかじめ決めた正解にたどり着く割合で、実際の生徒の指導後の答えとは比べていない。模擬生徒でAIチューターを試す道具は既に安く提供されており、それと違うと言える根拠を出せない。英作文と数学の学習データは非商用条件で、この評価に払う顧客も出典で確かめられなかったため no-go とする。

## 1. 研究の中身

- 何の研究か: Microsoft Research とイリノイ大学が、生徒一人ひとりの答え方と、指導を受けた後の答えの変化をまねる LLM「StudentSim」を発表した（https://www.microsoft.com/en-us/research/blog/simulating-student-learning-for-better-ai-tutoring/）。
- 新しい点: 多くの生徒の記録で共通の傾向を学ばせ、次に一人の記録で追加学習する。元のモデルは Qwen3-4B で、対象はチェス30人、第二言語の英作文15人、数学15人（https://arxiv.org/html/2609.01591）。
- 著者の位置づけ: 製品ではなく教室でも使っていない。学習の成果や安全性を測るには人での試験が欠かせないとする（https://www.microsoft.com/en-us/research/blog/simulating-student-learning-for-better-ai-tutoring/）。
- 利用条件: コードは MIT（https://github.com/microsoft/StudentSim）。英作文のデータ EFCAMDAT は非商用研究に限る（https://ef-lab.mmll.cam.ac.uk/assets/pdf/EFCamDat-User-Agreement-2023.pdf）。数学の FoundationalASSIST は CC BY-NC 4.0（https://huggingface.co/datasets/ASSISTments/FoundationalASSIST）。チェスのデータは CC0 が元だが、確認時点の説明では配布用ファイルは未公開だった（https://github.com/microsoft/StudentSim/blob/main/data/chess/README.md）。

論文の主な結果（https://arxiv.org/html/2609.01591）。値はすべて高いほどよい。

| 分野 | 忠実度 StudentSim | 忠実度 GPT-5.4 | 反応性 StudentSim | 反応性 GPT-5.4 |
|---|---:|---:|---:|---:|
| チェス | 0.5150 | 0.2316 | 0.9067 | 0.7186 |
| 英作文 | 0.5624 | 0.5141 | 0.6417 | 0.5950 |
| 数学 | 0.6384 | 0.6121 | 0.9181 | 0.7099 |

チェスの忠実度は GPT-5.4 の2倍を超えるが、英作文と数学の差は 0.05 と 0.03 ほどにとどまる。チェスでは、指し手予測モデル Maia2 も 0.4535 に達している。

### 評価実験の中身

**StudentSimEval（用途との一致: partial）**

- 問題: 忠実度は、生徒の情報と問題を入力し、その生徒が実際に出した答え（チェスの手、英作文の誤りの傾向、数学の4択）をどれだけ再現するかを測る。反応性は、問題・生徒の誤答・指導文を入力し、あらかじめ決めた正解に直せた割合を測る。
- 比べた条件: 同じ評価用の記録で、StudentSim（Qwen3-4B を集団の記録で学習後、生徒ごとに追加学習）と、生徒の情報をプロンプトで渡した GPT-4o・GPT-5.4、チェスは指し手予測モデル Maia2、英作文と数学は未学習の Qwen3-4B を比べた。チェスでは StudentSim の入力にだけ Maia2 由来の候補手の一覧が入る。
- 用途との違い: 用途は指導の良し悪しを実際の生徒の代わりに判定することだが、この評価は決めた正解に直せるかを測り、実際の生徒の指導後の答えとの一致は測っていない。
- 原文: "a per-student continuation target would entangle R with the student-specific response patterns already measured by F"（https://arxiv.org/html/2609.01591、付録F.1）。著者は、実際の生徒の指導後の答えを目標にしない理由をこう説明し、規模を広げて集める費用も理由に挙げている。
- 指導文の出どころ: チェスと数学の指導文は LLM が書いた。英作文は教師の訂正を定型文にした。つまりチェスと数学では、実際の生徒がその指導を読んだ記録はない。
- ここからの推論: 正解に直るほど点が高いので、教えればすぐ分かる「素直すぎる生徒」も高得点になる。反応性の高さは、実際の生徒に近いことの証拠にはならない。

**チェスのチューターの強化学習（用途との一致: different、判定の根拠に使わない）**

- 問題: 盤面と生徒の悪手を入力し、チューターのモデルが指導文を書く。競技者8人が条件を伏せて、正確さ・指導の質・個別化を採点した（30局面、74件の評価）。
- 比べた条件: 同じ初期モデルで、強化学習なし、GPT-5.4 が生徒役の報酬、StudentSim の報酬の3条件。StudentSim の条件だけ、指導の型と盤面の誤りを見る2つの判定器も報酬に掛けている。使ったのは生徒ごとのモデルではなく集団で学習したモデル。
- 結果: 重大な誤りのない回答の割合は StudentSim の報酬 90.5%、強化学習なし 75.7%、GPT-5.4 の報酬 71.6%。
- 用途との違い: チューターを訓練する実験で、既存のチューターの優劣を模擬生徒で当てる実験ではない。判定器の有無も同時に違うため、正確さの差を生徒シミュレーターだけの効果とは言えない。
- 原文: "multiplies the move-quality base by a style gate and a perception gate"（https://arxiv.org/html/2609.01591、付録E.5）

### ほかの研究から分かること

- ACL 2026 の論文は、算数・数学の指導対話で、プロンプトだけの模擬生徒は出来が悪く、追加学習しても性能は限られると報告した（https://arxiv.org/abs/2601.04025）。
- プログラミングの ParaStudent は、指導が実際に取り入れられたかの見分けで AUC 0.80 を報告した（https://arxiv.org/abs/2507.12674）。実際の反応と照らす評価は可能で、StudentSim に足りない部分を示している。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 2025年度 3,923億5,000万円（見込み、前年度比2.7%増）。2026年度予測 3,978億円（同1.4%増） | 国内 eラーニング市場（法人向け＋個人向け、提供事業者の売上高） | https://www.yano.co.jp/press-release/show/press_id/4077 |
| 2025年度 2兆8,705億1,000万円（前年度比0.5%増） | 国内の教育産業全体（主要15分野） | https://www.yano.co.jp/press-release/show/press_id/4210 |
| 2025年 21.1億ドル、2033年 177.2億ドル（2026〜2033年の年平均成長率30.5%） | 世界の AI チューター市場（Grand View Research） | https://www.gii.co.jp/report/grvi1654147-ai-tutors-market-size-share-trends-analysis-report.html |
| 2025年 35.5億ドル、2030年 64.5億ドル（年平均成長率12.69%） | 世界の AI チューター市場（Mordor Intelligence） | https://www.mordorintelligence.com/industry-reports/ai-tutors-market |

AI チューター市場の数字は2社で大きく違い、対象期間も違う。どちらも学習者や学校が使う製品の市場で、開発元が買う評価ツールの市場ではない。

この研究で狙えるのは、AI チューターを自社で開発し、学習履歴を持ち、かつ実際の生徒での比較試験を十分に回せない会社に限られる。この条件に合う会社の数を示す出典は見つからなかった。国内の学習塾は2025年の倒産が46件で過去最多となり（https://www.zaikei.co.jp/releases/3247956/）、小規模な塾を直接の顧客にするのは難しい。

## 3. 競合と実装例

事前の調べでは外部向けの製品は見つからないとされていたが、実際には教育向けをうたう製品がある。

- **Future AGI**: 教育向けに、仮の生徒を作ってチューターと複数回会話させ採点する機能を提供。中核は Apache-2.0 で無料。StudentSim は実際の学習者の記録で訓練する点が違うが、指導後の反応が実際の生徒に近いという証拠がない。（https://futureagi.com/blog/ai-agent-simulation-tools-education/）
- **Coval**: 音声・チャットのエージェントの模擬テスト。累計調達3,100万ドル、顧客60超。教育専用ではなく、学習者ごとの誤答の再現は確認できなかった。（https://siliconangle.com/2026/06/24/coval-raises-28m-enterprises-push-voice-agents-production/）
- **Maxim AI / Okareo / Cekura**: 模擬の利用者で会話を試す商用製品。競合である Future AGI の比較記事による紹介で、各社の機能は個別に確かめていない。（https://futureagi.com/blog/ai-agent-simulation-tools-education/）
- **TutorMoments（Ai2）**: 実際の算数指導の記録と教師の判断を基準に、模擬生徒を相手にしたモデルの指導を採点する。データとコードを公開。StudentSim は生徒ごとの癖の再現に重点がある。（https://allenai.org/blog/tutormoments）
- **Learning Commons Evaluators**: 教育の専門家が作った基準で AI の出力を採点する。生徒の反応は模擬しない。（https://learningcommons.org/evaluators/）

研究用の無料の道具も増えている。EvalConvoLearn は模擬学習者が実際の学習者に近いかを測る枠組みを公開し（https://arxiv.org/abs/2608.07497）、DAS2 はやる気を失った生徒の状態を再現する手順を示した（https://arxiv.org/abs/2609.12331）。

既存品があること自体は no-go の理由ではない。差別化の候補は「プロンプトで作った仮の生徒より、実際の生徒に近い」ことだが、指導後の反応についてその証拠がない。日本語や日本の教科に絞る案も、既存品では足りないという顧客の声を出典で示せなかった。

## 4. ビジネスモデル

- **月額＋従量課金の SaaS**: Coval（月100ドルと500ドルのプラン、超過は1分0.25ドル、大口は月4,500ドルから）（https://www.coval.ai/pricing）
- **オープンソースの中核＋従量課金**: Future AGI（無料枠、月29ドル・150ドルの最低利用額、LLM 採点は1,000回1ドル）（https://futureagi.com/pricing）

事業にするなら、払うのは学習アプリの開発責任者で、月額と試験回数に応じた従量課金が自然である。粗利は、生徒ごとの追加学習と推論の GPU 費、結果を確かめる人件費で決まる。立ち上げは、1社の過去データでの検証、受託、SaaS の順になる。ただし、近い製品の入口価格は月29〜100ドルで、検証の人件費をまかなえる単価が通るかは分からない。

## 5. 提供の形

- 学習アプリの開発チーム向けの検査 API。指導文やプロンプトを変えるたびに、模擬の生徒群で前の版と比べる
- 顧客の環境内で学習・評価まで行う導入型ソフト。学習履歴を外に出せない教材会社や塾の開発部門が使う
- 評価の受託。教材会社の過去の記録で模擬生徒を作り、実際の生徒の結果と合うかを報告する

## 6. 技術スタック

- Qwen3-4B-Instruct と LoRA（集団で学習後、生徒ごとに追加学習）
- StudentSim の公開コード（MIT ライセンス）
- vLLM などの推論基盤と GPU
- 顧客の学習履歴、指導文、指導後の解答の記録
- 回帰テスト用の API と比較画面

## 7. 規模の分類

small。元のモデルは 4B と小さく、論文の主な実行は A100（40GB）で約390 GPU時間、試行を含む全体で約1,000 GPU時間だった（https://arxiv.org/html/2609.01591）。工場や専用設備は要らない。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|:-:|---|---|
| 顧客の課題の強さ | △ | Khan Academy は半年で約20件の製品試験を行い、実利用で次の問題の正答率を測っており、改善を確かめる需要はある。一方、教育業界のニュースレターは、多くの企業が公開の評価基準での測定すら試していないと書く。外部の模擬生徒に払う顧客は確かめられなかった。 | https://blog.khanacademy.org/?p=21314<br>https://edtechinsiders.substack.com/p/new-tutoring-benchmarks-continue |
| 市場規模と成長 | △ | AI チューター市場は伸びる予測だが、調査会社で成長率が12.69%と30.5%に分かれる。開発元向けの評価ツールだけの市場規模は見つからなかった。 | https://www.mordorintelligence.com/industry-reports/ai-tutors-market<br>https://www.gii.co.jp/report/grvi1654147-ai-tutors-market-size-share-trends-analysis-report.html |
| 競合と差別化 | × | 既存品があるからではなく、違いを証明できないため。売りになる「実際の生徒に近い反応」は、指導後については論文で測っていない。 | https://arxiv.org/html/2609.01591<br>https://futureagi.com/blog/ai-agent-simulation-tools-education/ |
| 技術の成熟度 | △ | TRL 3〜4 相当（筆者の目安）。公開データでの評価とチェスの概念実証まで。著者は製品ではなく、教室でも使っていないとする。 | https://www.microsoft.com/en-us/research/blog/simulating-student-learning-for-better-ai-tutoring/ |
| 必要な資金と期間 | △ | 論文の主な実行は A100（40GB）で約390 GPU時間と小さい。ただし、実際の生徒の結果と合うかを確かめる試験の費用と期間は見積もれていない。 | https://arxiv.org/html/2609.01591 |
| 規制・法務 | △ | 日本では改正個人情報保護法で、16歳未満の同意取得などを法定代理人を対象とすることが明文化される。学習履歴を預かるなら設計に入れる必要がある。 | https://www.ppc.go.jp/files/pdf/260826_zentaizou.pdf |
| 知財とライセンス | △ | コードは MIT。英作文の EFCAMDAT は非商用研究に限り、数学の FoundationalASSIST は CC BY-NC 4.0。英作文と数学は、商用利用できるデータを別に用意する必要がある。特許は調べていない。 | https://github.com/microsoft/StudentSim<br>https://ef-lab.mmll.cam.ac.uk/assets/pdf/EFCamDat-User-Agreement-2023.pdf<br>https://huggingface.co/datasets/ASSISTments/FoundationalASSIST |
| 販売チャネル | △ | 開発者向けの直販と API が考えられるが、国内で導入を決める部署や予算は確かめられなかった。 | 出典なし（確認できず） |
| 収益性（単価・継続性） | △ | 近い製品の入口価格は月29〜100ドルと低い。生徒ごとの学習と検証の手間を上乗せした価格が通る根拠はない。 | https://futureagi.com/pricing<br>https://www.coval.ai/pricing |
| 主なリスクと打ち手 | △ | 模擬生徒で良かった指導が実際には効かないことが最大のリスク。過去の A/B テストの勝敗を模擬生徒が当てられるかを、先に1社で確かめる。 | https://www.microsoft.com/en-us/research/blog/simulating-student-learning-for-better-ai-tutoring/ |

## 見直す条件

次の2つがそろえば、go を検討し直せる。

1. 実際の生徒の指導後の答え、または過去の A/B テストの勝敗を、模擬生徒がプロンプトだけの方法より正しく当てた結果が出る。
2. 自社の学習履歴を商用で使える教材会社が、有償の試験導入に応じる。

国の動きは追い風になりうる。文部科学省の検討資料は、事業者に求める具体的な手法が現行の指針では明確でないとし、AI セーフティ・インスティテュート（AISI）の教育分野の作業部会での検討にも触れている（https://www.mext.go.jp/content/20261223-mxt_shuukyo01-000054295_010.pdf）。ただし、模擬生徒での試験を求めるものではない。

## 確かめられなかったこと

- 外部の模擬生徒サービスに払っている教育企業の実例と、その金額
- 開発元向けの教育 AI 評価ツールだけの市場規模
- 関連特許の有無
- Maxim AI、Okareo、Cekura の機能（競合の比較記事だけで確認）
