# NMR スペクトルから分子構造を推定・検証するエージェント

判定: **no-go** / 規模: small

候補構造を前向き計算で検証する構成は有望だが、根拠は公開論文から選んだ20化合物の試験で、未公開の社内試料での性能は示されていない。構造確認の需要は大手製薬で確かめられたものの、そこには ACD/Labs などが既に入り、1D NMR だけの手軽な推定は汎用 LLM と Google 自身の再構築手順で代替できる。既存品では足りずに支払う顧客を出典で示せなかったため no-go とする。

## 1. 研究の中身

- 何の研究か: Google Research が、分子式と実測の 1D NMR（1H・13C）から分子の平面構造を推定する仕組みを発表した（https://research.google/blog/transforming-raw-nmr-spectra-into-precise-molecular-structures/）。論文は査読前の arXiv 版である（https://arxiv.org/abs/2612.28288）。
- 新しい点: LLM のチームが候補を出し、候補ごとに NMR を前向きに計算して実測と照らし、食い違えば直して計算し直す。Web とデータベースは使わない（https://arxiv.org/html/2612.28288）。
- 前向き計算の精度: 交換しない 1H の平均絶対誤差は、4つのデータセットで 0.101〜0.168 ppm（https://arxiv.org/abs/2612.28288）。ただし一部のデータは、予測モデルの学習や調整に使ったものと重なりうると論文が断っている（https://arxiv.org/html/2612.28288）。
- 利用条件: 論文は CC BY 4.0（https://arxiv.org/html/2612.28288）。NMRNet のコードは MIT（https://raw.githubusercontent.com/Colin-Jay/NMRNet/main/LICENSE）、公開データは CC BY 4.0（https://zenodo.org/records/14279498）。Google の付属資料に固有の利用条件と特許の記載は見つからず、評価に使った部品の一部は未公開である（https://arxiv.org/pdf/2612.28288）。

### 評価実験の中身

**20化合物の構造推定。** 分子式、溶媒、1H・13C のピーク表を渡し、平面構造を順位つきで答えさせる。立体化学は採点しない。

- チームは1位の正解が 95.0%（19/20）、3位以内が 100%。単体の上位モデル5種は 50.0〜80.0%（https://arxiv.org/abs/2612.28288）。
- 単体側にも同じ分子式・溶媒・ピーク表を渡しているが、道具は RDKit だけで NMR の検証は使えない。原文: "All standalone single-agent baselines received the same formula, solvent, and peak lists in the standard RDKit-only single-agent environment"（https://arxiv.org/html/2612.28288）。したがって、この差をチーム化だけの効果とは言えない。
- 95% 信頼区間はチームが 76.4〜99.1%、単体で最良の Gemini 4 Neon が 58.4〜91.9% で重なる（https://arxiv.org/pdf/2612.28288）。
- 20問の半分は、チームの土台でもある Gemini 4 Argon が単体で苦手だった問題から選ばれた（https://research.google/blog/transforming-raw-nmr-spectra-into-precise-molecular-structures/）。そのため「単体のほぼ2倍」という差は、問題の選び方で大きく見えている可能性がある（筆者の解釈）。
- 出題は公開論文の化合物で、モデルが事前学習で見ていた可能性を排除できないと論文が認めている（https://arxiv.org/html/2612.28288）。

用途との違い（partial）: 想定用途は、合成した未公開化合物の生スペクトルから予定の構造かを確かめる作業で、試験は公開論文の純品について、整えられたピーク表から構造を当てる問題である。

**2×2 の切り分け。** モデルを Gemini 4 Argon に固定し、チームの有無と NMR 検証の有無を変えた。

| | RDKit のみ | NMR 検証あり |
|---|---|---|
| 単体 | 50% | 65% |
| チーム | 35% | 95% |

出典: https://arxiv.org/abs/2612.28288（65%・35%・95% と単体の範囲）、https://arxiv.org/pdf/2612.28288（条件ごとの道具）。原文: "suggests this lift requires both multi-agent reasoning and the NMR verifier"。検証なしでチームにすると、単体より下がっている。

用途との違い（partial）: 20問・1モデルでの切り分けで、予定構造の合否判定や、実測 2D NMR・自動ピーク検出を使う業務は試していない。

**別の研究が示す注意点。** 別グループの単体エージェントは、van Bramer のデータで 80%、AstraZeneca のデータでは 19% だった（https://icml.cc/virtual/2026/73497）。仕組みが違うので Google の方式の性能を示すものではないが、データが変わると正解率が大きく変わりうる。

## 2. 市場

- 2025年 12.3億ドル → 2030年 15.9億ドル（年5.17%）: NMR 分光の世界市場。装置を含む（Mordor Intelligence）（https://www.mordorintelligence.com/industry-reports/nuclear-magnetic-resonance-spectroscopy-market）
- 2025年 16.8億ドル → 2035年 28.7億ドル（2026〜2035年に年5.50%）: NMR 分光の世界市場（Precedence Research。上とは推計が異なる）（https://www.precedenceresearch.com/nuclear-magnetic-resonance-spectroscopy-market）
- 2025年 12.3億ドル → 2031年 20.6億ドル（2026〜2031年に年9.11%）: 分光ソフト全体の世界市場。赤外・ラマン・質量分析などを含み、NMR だけの額ではない（Mordor Intelligence）（https://www.mordorintelligence.com/industry-reports/spectroscopy-software-market）
- 2025年度 1兆7683億円（前年度比6.5%増）: 日本の医薬品製造業の研究費（総務省）。顧客側の予算の全体で、解析ソフトの市場ではない（https://www.stat.go.jp/data/kagaku/kekka/youyaku/pdf/2026youyak.pdf）
- 2025年 3,040億円（前年比105.1%）: 日本の低分子医薬品原薬の受託製造（矢野経済研究所）。顧客候補の業界の規模（https://www.yano.co.jp/press-release/show/press_id/4262）

取れる市場（SAM）は、低分子を日常的に合成し、NMR で構造を確かめている製薬・受託合成・大学の研究室の解析ソフト予算に限られる。装置の市場や製薬の研究費全体は対象ではない。NMR の構造確認だけの市場規模は見つからなかった。

## 3. 競合と実装例

- **ACD/Labs NMR Workbook Suite（ASV）**: AstraZeneca が2023年12月から全社の探索部門で試験導入。1H と HSQC を自動で取り込み、反応予測で作った候補を順位づけする。Google の研究は候補を自ら作り直して検証できるが、業務データでの比較はない（https://www.acdlabs.com/wp-content/uploads/download/app/nmr/appnote-automated-structure-verification-astrazeneca.pdf）
- **Mnova Verify（Mestrelab / Bruker）**: 予定の構造が NMR・LC/GC-MS と合うかを一括で自動判定する製品。Google の研究は予定構造がなくても候補を出せる（https://mestrelab.com/main-product/verify）
- **Mnova Structure Elucidation**: 1D・2D NMR から構造を組み立てる市販の CASE。Google の研究は 1D だけで候補を絞るが、直接の比較はない（https://store.sciy.com/products/mnova-structure-elucidation-annual-industrial-single-license）
- **汎用 LLM（Claude など）**: 分子式と 1D のピーク表を渡すだけで構造候補を出せる。検証の計算と証跡が付く点が差になるが、手軽な用途は代替される（https://www.anthropic.com/research/making-claude-a-chemist）
- **Google Antigravity での再構築**: Google が技術報告を読み込ませて同種の仕組みを作る手順を公開している。後発企業が同じ構成を売る根拠を弱める（https://research.google/blog/transforming-raw-nmr-spectra-into-precise-molecular-structures/）
- **NMRAgent・Inverse-IMPRESSION（研究）**: 実測 NMR からの構造推定を狙う別の研究。同じ条件での比較はない（https://arxiv.org/abs/2606.29776）

**需要はあるが、大手の席は埋まりつつある。** AstraZeneca は構造異性体の区別が ASV の難所だと述べ、自動ピーク検出は手作業に劣ったとしている。候補どうしを比べる方式では、HSQC か 13C を使うと自律運用に必要な精度に近づいた（https://www.acdlabs.com/wp-content/uploads/download/app/nmr/appnote-automated-structure-verification-astrazeneca.pdf、ACD/Labs が作成した資料）。Novartis も、オープンアクセスの装置で取った 1D・2D データをすべて ACD/Labs の ASV で自動処理すると発表している（https://nmrdg.org.uk/wp/wp-content/uploads/2026/03/ASV2026-program-final.pdf）。

**未解決の課題も残る。** 似た異性体99組の研究では、真陽性率90%の条件で、1H NMR か IR の片方だけだと 27〜49% の組を判定できず、両方を使うと 0〜15% に減った（https://pubs.rsc.org/en/Content/ArticleLanding/2025/SC/D5SC06866E）。ただしこれは IR を足す効果で、Google の方式の根拠ではない。

**空いている席を示せなかった。** 考えられるのは「2D を測らず、専任の NMR 担当者もいない中小の研究室」である。Anthropic は、従来の構造解析ソフトは 2D NMR・専門の訓練・ライセンスを要することが多いとする一方、自社の汎用モデルが 1D のピーク表と分子式だけで構造を出せたと報告している（https://www.anthropic.com/research/making-claude-a-chemist、自社による15問の試験）。この席は汎用 LLM が先に埋める可能性が高く、専用品に支払う顧客の出典は見つからなかった。

## 4. ビジネスモデル

- **席数ごとの年間ライセンス**: Mnova Structure Elucidation 産業向け 年3,815ユーロ、Mnova Verify 産業向け 年750ユーロ（1名。Verify は Mnova NMR と NMRPredict が別に必要）（https://store.sciy.com/products/mnova-structure-elucidation-annual-industrial-single-license）
- **1検体ごとの受託**: 愛媛大学の受託試験料金（2018年の表）: 1H 23,000円、13C 38,000円、HH COSY 45,500円。測定の料金で、構造解析の料金ではない（https://www.adres.ehime-u.ac.jp/bumon/jyutaku2018.pdf）

- 誰がいくら払うか: 合成部門か分析部門が席数で払う形が自然で、Mnova の化学者向けセットは産業用1名で年2,545ユーロ（https://store.sciy.com/products/mnova-suite-chemist-annual-industrial-single-license）。これが価格の目安になる。
- 粗利: 検証の計算は CPU で1化合物あたり 11.5〜218.3 秒だが、LLM のトークン数は報告されていない（https://arxiv.org/pdf/2612.28288）。候補の探索が長引くほど原価が増えるため、定額制では粗利を見積もれない。
- 立ち上げの順番（仮に進めるなら）: 受託合成会社1社の過去データで誤判定率を測る、次に既存ソフトのプラグインにする、最後に自動測定と連携する。

## 5. 提供の形

1. 合成化学者が、精製後の 1H・13C と予定構造・副生成物の候補を入れ、順位と食い違うピークを見る社内設置型の Web アプリ
2. Mnova などの処理済みデータを受け取り、候補の順位と根拠を返すプラグイン
3. 受託合成会社が納品書に付ける、位置異性体の検討記録を作る 1検体ごとのサービス

## 6. 技術スタック

- RDKit（構造の妥当性の検査と候補の操作）
- NMRNet / Uni-Mol（化学シフトの前向き予測、CPU で動作）
- ETKDGv3 / MMFF94s（立体配座の生成）
- SciPy のハンガリアン法（ピークの割り当て）
- 外部 API または社内で動かす LLM と、エージェントの制御
- NMR の生データの読み込みと自動ピーク検出
- 監査ログと、化合物登録システム・電子実験ノートとの連携

## 7. 規模の分類

small。前向き計算は CPU で動き、主要な部品が公開されているため、試作に工場や専用装置は要らない（https://arxiv.org/html/2612.28288）。難しいのは開発費より、未公開の実測データで性能を示すことである。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | AstraZeneca のヨーテボリ拠点だけで週に数百化合物の構造を確認し、誤った構造は設計を誤らせるとされる。ただし大手の例で、中小企業の課題の強さは確認できなかった | https://www.acdlabs.com/wp-content/uploads/download/app/nmr/appnote-automated-structure-verification-astrazeneca.pdf |
| 市場規模と成長 | △ | 分光ソフト全体で2025年12.3億ドル、年9.11%成長の推計。NMR の構造確認だけの額は確認できず、その一部にとどまる | https://www.mordorintelligence.com/industry-reports/spectroscopy-software-market |
| 競合と差別化 | × | 大手には ACD/Labs が入り、個人向けには市販品と汎用 LLM がある。Google も再構築の手順を公開した。それらで足りない顧客が誰かを出典で具体的に示せなかった | https://research.google/blog/transforming-raw-nmr-spectra-into-precise-molecular-structures/ |
| 技術の成熟度 | △ | TRL 4 程度（筆者の見立て）。20化合物の試験で、分子式が既知、純品、ピーク検出済みが前提。2D は予測だけで実測との評価がない | https://arxiv.org/pdf/2612.28288 |
| 必要な資金と期間 | △ | 前向き計算は CPU で動き、試作は少人数で可能。未公開の実測データを使った検証と、装置・社内システムとの連携が費用の中心になる（筆者の見立て） | https://arxiv.org/html/2612.28288 |
| 規制・法務 | △ | 未公開の化合物構造を外部の LLM に送ることへの顧客の制約が見込まれる。医薬品の品質管理に使う場合の要件と輸出管理は未調査 | なし（未調査の点を含む） |
| 知財とライセンス | △ | 論文は CC BY 4.0、NMRNet のコードは MIT、公開データは CC BY 4.0。Google の付属資料は個別の利用条件を確認できず、一部の部品は未公開。スタンフォード大学にも近い技術の案件（S24-328）がある | https://raw.githubusercontent.com/Colin-Jay/NMRNet/main/LICENSE |
| 販売チャネル | △ | 装置メーカー系のストアと既存ソフトが化学者の接点を持つ。新規参入者はプラグインか、受託合成会社との共同検証から入ることになる | https://store.sciy.com/products/mnova-verify-annual-industrial-single-license |
| 収益性 | △ | 既存品は1名あたり年750〜3,815ユーロで、価格の上限の目安になる。1化合物あたりの LLM の費用は論文で報告されず、粗利を見積もれない | https://store.sciy.com/products/mnova-structure-elucidation-annual-industrial-single-license |
| 主なリスクと打ち手 | △ | もっともらしい誤りが化合物登録に入るのが最大のリスク。合否を自動で決めず、判定保留と追加測定の提案を必ず出し、顧客の過去データで誤判定率を先に測る | https://www.acdlabs.com/wp-content/uploads/download/app/nmr/appnote-automated-structure-verification-astrazeneca.pdf |

### 見直す条件

- 未公開の社内試料で、既存の ASV より誤判定が少ないことが独立に示される。
- 2D NMR を測らない研究室が、汎用 LLM ではなく専用品に支払う例が見つかる。
- Google の付属資料と未公開部品の商用利用の条件が明らかになる。

### 確かめられなかったこと

- 論文の HTML 版は 3.1 節の途中で変換が切れていた。3.2 節以降の数字（信頼区間、切り分けの条件、計算時間、限界）は PDF を WebFetch の要約で読んだもので、原文の逐語では確認していない。
- NMR の構造確認ソフトだけの市場規模、ACD/Labs の価格、中小の研究室の支払い意思。
- 医薬品の品質管理で使う場合の規制要件と、輸出管理の該当性。
- スタンフォード大学の案件（S24-328）の特許の状況（https://techfinder.stanford.edu/technology/method-predict-molecular-identity-routine-h1-and-c13-nmr に記載なし）。
