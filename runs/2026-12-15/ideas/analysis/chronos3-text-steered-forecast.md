# Chronos-3（自然言語で補正できる時系列予測）の事業化分析

- id: chronos3-text-steered-forecast
- 判定: **go（条件付き）** / 規模: **small**
- 調査日: 2026-12-15

## 1. 研究の中身
- 発表: Amazon Science「Introducing Chronos-3: Steering forecasts with natural language」（2026-12-04）
  https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language
- 何が新しいか: 時系列基盤モデルに、自然言語の文脈（祝日、新店舗、移行など）を入力できる。テキストは LLM が決まった形の文に変換し、テキストエンコーダが前置トークンにする。任意の期間の合計・最大・最小を直接予測する集約層もある（同ブログ）。
- テキストの入り方（2026-12-15 審査で追記）: テキストの埋め込みを小さな射影（projection）で1つのトークンにし、系列のトークンの前に置く。これにより全ての層が履歴と一緒にテキストを参照できる（https://huggingface.co/amazon/chronos-3）。エンコーダは凍結した（学習しない）Qwen3-Embedding-0.6B。文が指す時点には二値のイベント印（binary event markers）を入れる。学習は合成イベントから作った定型文（templated statements）で行う（https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language）。
- 有用性の数値（発表元の自己報告。独立検証や論文は見つからない）:
  - 新ベンチマーク fev-text で、テキスト文脈を加えると予測誤差が平均約30%減。事例では、イースターマンデーの電力負荷で53%、新しいスーパーで79%、クラウドのモデル移行で92%減（同ブログ）。
  - 集約層は、各ステップの予測を単純に合計する方法に比べて、fev-bench の誤差を最大30%減らす（同ブログ）。
  - Opus 5.5 に Chronos-3 の予測を修正させる方式（revision）と比べて、Opus 5.5 を翻訳役にした Chronos-3 は約12倍速く、1,000予測あたり約$27対約$1,120（約98%減）。$27 は翻訳役の LLM を含めた数字で、Chronos-3 単体の原価ではない。skill score は 59.1 で、revision 方式の 62.1 より少し低い。Opus 5.5 が直接予測する方式（direct）は 61.7（同ブログ。https://www.marktechpost.com/2026/12/05/amazon-chronos-3-time-series-foundation-model/ も同じ数字を自己報告として紹介）。（2026-12-15 審査で訂正）
- サイズ: Tiny 25M / Mini 46M / Small 156M / Base 473M / Large 1.5B。Base と Large は GPU が必要（https://huggingface.co/amazon/chronos-3）。
- ライセンス・利用条件:
  - 重みは Apache 2.0（ブログ、HF モデルカードの「License: apache-2.0」）。商用利用可。学習データ各ソースのライセンスは TRAINING_DATA.md を参照とある（HF）。
  - GitHub README はバッジが「MIT」なのにリンク先が Apache-2.0 で、表記が食い違っている（https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/README.md）。商用前に確認が必要。
  - テキストによる補正には翻訳役の LLM が必要。公式に用意されているのは Amazon Bedrock 上の Claude を呼ぶ BedrockTranslator だけで、AWS の認証情報が要る。数値の予測自体はローカルで動く（HF モデルカード、https://letsdatascience.com/blog/amazon-chronos-3-plain-english-forecasts-run-through-bedrock）。初回使用時に Qwen3-Embedding-0.6B（1.2GB）をダウンロードする。
  - ファインチューニングは「coming soon」で未提供。学習データは 2025-01-15 まで（HF）。
  - 日本語のメモで効くかは、どの出典にも書かれていない。
  - 特許: 調べた範囲では見つからない（未確認）。

## 2. 市場
| 数字 | 範囲 | 出典 |
|---|---|---|
| 2025年 46.9億ドル → 2030年 78.2億ドル（年平均成長率 10.78%）。中小企業セグメントの成長率は 15.86% で、企業規模別では最も高い（2026-12-15 審査で訂正） | 世界の需要計画ソリューション（ソフトウェアとサービス） | Mordor Intelligence https://www.mordorintelligence.com/industry-reports/demand-planning-solutions-market |
| 2033年 117.1億ドル（2025〜2033年の年平均成長率 10.4%） | 世界の需要計画ソリューション | Grand View Research https://www.grandviewresearch.com/press-release/global-demand-planning-solutions-market |
| 2025年 3,083億円 → 2030年 2兆3,851億円（予測） | 日本の AI プラットフォーム市場（IDC Japan、2026年3月。需要予測に限らない広い市場） | 総務省 情報通信白書 令和8年版 https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/text/nd219100.txt |
| 卸売業・小売業 964,106 事業所、宿泊業・飲食サービス業 371,131 事業所（2024年6月1日現在）（2026-12-15 審査で訂正） | 日本の見込み顧客の母数（経済センサス‐基礎調査の民営事業所、全規模） | 総務省統計局 令和6年経済センサス https://www.stat.go.jp/data/e-census/2024/pdf/kekka_k.pdf |

- 調査会社2社は、ほぼ同じ範囲の市場で年10%台の成長を見込んでいる。2025年の金額を出しているのは Mordor だけ。
- 日本の「需要予測ソフト」だけの市場規模は、公的統計でも調査会社の公開情報でも見つからなかった。
- この研究で取りにいける市場（SAM）: 日本の小売・飲食・EC のうち、数店舗〜数十店舗規模で、POS やカートのデータはあるが、専任の需要予測担当や大手 SCM ツールを持たない事業者。そのうち、イベント・新店・販促・工事といった数値にしにくい要因で予測が外れることに悩んでいる層。金額にはしない。

## 3. 競合と実装例
| 企業・製品 | 提供形態・資金 | 自然言語の文脈 | この研究で何が違うか |
|---|---|---|---|
| Goals「HANZO 自動発注」 | 外食チェーン向けクラウド。2026年2月に10億円のデット調達。曜日・天気・季節を考慮し、レシピ・レジ・予約と連携（https://thebridge.jp/2026/02/goals-raises-1-billion-yen-in-debt-financing-for-hanzo-expansion） | 記載なし | 現場が書いた一文（「近所で祭り」「改装で席数半分」）を予測に直接反映できる。顧客はチェーンに限らず、小規模・多業種に広げられる |
| ソフトバンク「サキミル」 | 小売・飲食向け SaaS。気象データと人流統計を使う。料金は非公開（https://www.softbank.jp/biz/services/analytics/sakimiru/） | 記載なし | 人流や天気で捉えられない店ごとの事情をテキストで補える |
| TRYETING「UMWELT」 | ノーコード需要予測。S/M/L の月額プランで、初期費用は月額3か月分（https://boxil.jp/mag/a12367/） | 記載なし | 手動の補正をパラメータ設定でなく文章で行える |
| Prediko（Shopify アプリ） | EC 向け。年間 GMV 連動で月$49〜$3,999（https://www.prediko.io/pricing） | 記載なし（https://apps.shopify.com/prediko?locale=en） | セールやインフルエンサー掲載などの予定を文章で入れて補正できる |
| Nixtla TimeGPT | 時系列基盤モデルの API・セルフホスト。2026年2月にシリーズAで1,600万ドル。「agentic forecasting」を追加。料金は問い合わせ制（https://pulse2.com/nixtla-16-million-raised-for-time-series-intelligence-platform 、https://www.nixtla.io/docs/introduction/timegpt_subscription_plans.md） | 確認できず | 開発者向けの基盤。現場向けの完成品ではない。Chronos-3 は重みが無料なので推論原価を抑えられる |
| Google TimesFM-3（BigQuery AI.FORECAST） | 多変量と、将来値が分かっている共変量（販促・天気）に対応。2026-08-31 発表（https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/） | 記載なし（数値の共変量のみ） | 数値にできない事情を文章で入れられる |
| Salesforce MoiraiAgent | LLM が予測モデルを選び、自然言語の文脈で将来の予定イベントを調整する。公開コードは研究用途限定（https://www.salesforce.com/blog/moiraiagent/） | あり | 研究用途に限られ、商用の単体製品にはなっていない。Chronos-3 は Apache 2.0 で商用利用できる |
| Amazon Forecast | 2024-07-29 に新規顧客の受付を終了（https://aws.amazon.com/blogs/machine-learning/transition-your-amazon-forecast-usage-to-amazon-sagemaker-canvas） | — | 中小向けのマネージド予測に空白が残っている |

- 差別化: 日本の中小向け需要予測製品のうち、調べた範囲では「現場の自由記述で予測を補正する」機能を公式に掲げるものは見つからなかった。言えるのは、ここが差別化になるという点まで。
- 弱み: 重みが Apache 2.0 で誰でも使えるため、HANZO やサキミルのような既存の事業者も同じ機能を短期間で足せる。差別化は技術ではなく、業種ごとのテンプレート、POS 連携、現場での入力習慣で保つ必要がある。

## 4. ビジネスモデル（参考例）
1. **規模連動の SaaS 月額**（Prediko）: EC 事業者が年間 GMV に応じて月$49〜$3,999 を払う（https://www.prediko.io/pricing）。推論は CPU で動く小さいモデルで足りることが多く、粗利は高くなりやすい。立ち上げは、アプリマーケットで無料トライアル → 有料化。
2. **店舗・業務単位のクラウド＋導入支援**（Goals HANZO）: 外食チェーンが店舗単位で払い、レジ・予約と連携する。デット調達で営業と導入体制を広げている（https://thebridge.jp/2026/02/goals-raises-1-billion-yen-in-debt-financing-for-hanzo-expansion）。導入支援の人件費で、最初は粗利が下がる。
3. **オープンなモデル＋商用 API・エンタープライズ**（Nixtla）: OSS で開発者を集め、API・セルフホストを法人に売る（https://pulse2.com/nixtla-16-million-raised-for-time-series-intelligence-platform）。
- 本案の順番: (1) 業種を1つに絞る（例: 個人〜中規模の飲食や EC）→ (2) POS・カートの CSV またはアプリ連携で無料診断 → (3) 月額 SaaS。変動費は翻訳役 LLM の呼び出し料金。発表元の試算では Opus 5.5 を使うと 1,000予測あたり約$27（ブログ）。Haiku 系にすれば下がる見込みだが、金額は未確認。

## 5. 提供の形
1. **Shopify / 国内カートのアプリ**: EC の店長が「来週インスタで紹介される」「12/20からセール」と書くと、SKU ごとの発注量の目安が更新される。
2. **POS 連携の Web アプリ（飲食・小売の店長向け）**: 毎朝、来客数・仕込み量の予測と、「近くで工事」「近所で祭り」「改装で席数半分」などのメモ欄を表示する。メモは予測に反映される。予約は HANZO も連携済みなので、予約データに出ない事情を差別化の例にする。（2026-12-15 審査で訂正）
3. **API（受託開発会社や POS ベンダー向け）**: テキスト付き予測をホワイトラベルで提供する。

## 6. 技術スタック
- モデル: Chronos-3（Small〜Base。Base 以上は GPU が必要）、Qwen3-Embedding-0.6B（自動で取得される）
- 翻訳役の LLM: Amazon Bedrock 上の Claude（公式の BedrockTranslator）。ほかの LLM を使う場合は自作が必要
- ライブラリ: chronos-forecasting[text] >= 3.0、pandas
- インフラ: AWS（Bedrock と、GPU または CPU の推論環境）。バッチ予測が中心で、夜間に一括実行
- データ: POS・カートの販売履歴（日次・SKU）、カレンダー、天気（任意）、利用者が書いたメモ
- 連携: Shopify API、国内 POS の API または CSV 取り込み

## 7. 規模の分類: small
重みは無料で商用利用でき、推論は小さいモデルとバッチ処理で済み、データは顧客自身の販売履歴だけで足りる。そのため、数人・数百万〜数千万円で MVP を作れる。工場、専用ハードウェア、重い規制への対応は要らない。

## 8. 参入の検証
| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | 外食で、需要予測による自動発注に10億円規模の資金が集まっている。発注業務とロスは現場の課題として認められている | https://thebridge.jp/2026/02/goals-raises-1-billion-yen-in-debt-financing-for-hanzo-expansion |
| 市場規模と成長 | ○ | 世界の需要計画市場は年10%台の成長。中小企業セグメントが最も伸びる（15.86%） | https://www.mordorintelligence.com/industry-reports/demand-planning-solutions-market |
| 競合と差別化 | △ | 自由記述での補正を掲げる国内の中小向け製品は見つからない。ただし重みが公開されているので、既存の事業者もすぐに追いつける | https://huggingface.co/amazon/chronos-3 |
| 技術の成熟度（TRL の目安 6） | △ | 重みと実装は公開済み。ただし数値は自己報告で、論文も独立検証もない。日本語メモの効果は不明。ファインチューニングは未提供 | https://www.marktechpost.com/2026/12/05/amazon-chronos-3-time-series-foundation-model/ |
| 必要な資金と期間 | ○ | OSS の重みと既存のクラウドで作れる。データは顧客のものを使う。MVP は数か月・小人数で作れる見込み（推定） | https://huggingface.co/amazon/chronos-3 |
| 規制・法務（個人情報） | △ | 販売データは基本的に個人情報ではない。ただしメモや予約情報に個人名が入る可能性があり、翻訳役の LLM が外部（Bedrock）を呼ぶので、委託先・越境移転の説明と入力制限が必要 | https://letsdatascience.com/blog/amazon-chronos-3-plain-english-forecasts-run-through-bedrock |
| 知財とライセンス | △ | 重みは Apache 2.0。ただし README のライセンス表記が食い違っており、学習データのライセンスは別ファイルで確認が必要 | https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/README.md |
| 販売チャネル | △ | Shopify などのアプリマーケットはすぐ使える。国内の POS 連携は個別に交渉が必要 | https://apps.shopify.com/prediko?locale=en |
| 収益性（単価・継続性） | △ | 中小向けは月$49〜程度の低単価になる（Prediko）。継続課金だが、単価が低いので解約率次第 | https://www.prediko.io/pricing |
| 主なリスクと打ち手 | △ | (1) 既存の事業者が同じ機能を追加する → 業種別のメモ雛形と連携の数で先行する。(2) 日本語で効かない → 着手前に自社データで日本語メモの効果を検証する。(3) 翻訳役 LLM のコストと AWS への依存 → 小さい LLM や他社 LLM で翻訳役を自作する | https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language |

× はない。△ が多いため「条件付き go」とする。最も重い条件は、日本語のメモで誤差が下がるかを、実際の販売データで確かめること。

## 確かめられなかったこと
- 日本語のテキスト文脈での精度（どの出典にも記載なし）
- 発表元の数値の独立検証・論文
- 日本の「需要予測ソフト」だけの市場規模
- HANZO・サキミル・UMWELT の具体的な価格と、今後の自然言語機能の計画
- Chronos-3 に関する特許の有無、学習データのライセンスの詳細
- Haiku 系を翻訳役にした場合の1予測あたりのコスト
