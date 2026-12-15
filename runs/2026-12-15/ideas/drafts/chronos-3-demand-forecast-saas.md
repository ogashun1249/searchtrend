---
type: idea
title: Chronos-3 需要予測の事業化 店長の一文で予測を直す中小向けSaaS
keyword: Chronos-3 需要予測 事業
slug: chronos-3-demand-forecast-saas
date: 2026-12-15
scale: small
level: 中級
description: Amazon の時系列モデル Chronos-3 は、文章で予測を補正できます。この性質を使い、店長のメモで発注量を直す中小の小売・飲食・EC向け需要予測SaaSを、条件付きで検討しました。
tags: [Chronos-3, 需要予測, 時系列基盤モデル, 小売, 飲食]
org: Amazon Science
sources:
  - https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language
  - https://huggingface.co/amazon/chronos-3
  - https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/README.md
  - https://letsdatascience.com/blog/amazon-chronos-3-plain-english-forecasts-run-through-bedrock
  - https://www.marktechpost.com/2026/12/05/amazon-chronos-3-time-series-foundation-model/
  - https://www.mordorintelligence.com/industry-reports/demand-planning-solutions-market
  - https://www.grandviewresearch.com/press-release/global-demand-planning-solutions-market
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/text/nd219100.txt
  - https://www.stat.go.jp/data/e-census/2024/pdf/kekka_k.pdf
  - https://thebridge.jp/2026/02/goals-raises-1-billion-yen-in-debt-financing-for-hanzo-expansion
  - https://www.softbank.jp/biz/services/analytics/sakimiru/
  - https://boxil.jp/mag/a12367/
  - https://www.prediko.io/pricing
  - https://apps.shopify.com/prediko?locale=en
  - https://pulse2.com/nixtla-16-million-raised-for-time-series-intelligence-platform
  - https://www.nixtla.io/docs/introduction/timegpt_subscription_plans.md
  - https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/
  - https://www.salesforce.com/blog/moiraiagent/
analysis: runs/2026-12-15/ideas/analysis/chronos3-text-steered-forecast.md
---

> **この記事のポイント**
> - Amazon Science が 2026年12月4日に発表した Chronos-3 は、「近くで祭り」のような文章で時系列予測を補正できるモデルです。
> - 数店舗〜数十店舗の小売・飲食・EC に、店長のメモで発注量の目安が変わる需要予測 SaaS を月額で売る案です。
> - 重みは Apache 2.0 で少人数でも作れます。ただし日本語メモで精度が上がるかは未確認で、実データでの確認が前提です。

## 研究：Chronos-3 は文章で予測を補正できる

Chronos-3 は、Amazon Science が 2026年12月4日のブログ「Introducing Chronos-3: Steering forecasts with natural language」で発表した時系列の基盤モデルです。過去の数値に加えて、祝日や新店舗などの事情を文章で入力できます。

発表元によると、ベンチマーク fev-text では文章の文脈を加えると予測誤差が平均約30%減りました。事例では、新しいスーパーで79%減っています。

ただし、数値はすべて発表元の自己報告です。調べた範囲では、論文も独立した検証も見つかりませんでした。

### なぜ事業になるのか

中小の店舗の予測は、近所の工事や祭り、改装など、予約データにも出てこない事情で外れがちです。既存製品では、こうした事情は人が後から手で直します。Chronos-3 なら、店長が書いた一文がそのまま予測に入ります。

原価も下がります。Opus 5.5 に Chronos-3 の予測を修正させる方式と比べ、Opus 5.5 を翻訳役にした Chronos-3 は 1,000予測あたり約$27 対 約$1,120 です（$27 は翻訳役込み）。精度の指標は 59.1 対 62.1 と少し低くなります（発表元）。

## 技術のしくみ：数字の列に付箋を貼る

1. 店長が「12/20 から近所で祭り」とメモを書く。
2. 翻訳役の LLM が、決まった形の文に書き直す。
3. テキストエンコーダがその文を前置トークンにする。
4. Chronos-3 が、前置トークンと過去の数値から将来の値を出す。

| 用語 | 意味 |
|---|---|
| 時系列予測 | 日ごとの売上など、順に並んだ数値の先を予想すること |
| 基盤モデル | 大量のデータで事前に学習し、追加学習なしで幅広く使えるモデル |
| テキストエンコーダ | 文章を数値のベクトルに変えるモデル |
| 前置トークン | 入力の先頭に足す文脈の情報 |
| ファインチューニング | 自社データで追加学習すること |

Base（473M）以上は GPU が必要です。翻訳役として公式にあるのは、Amazon Bedrock 上の Claude を呼ぶ BedrockTranslator だけです。ファインチューニングは未提供です。

### 技術スタック

| 層 | 使うもの |
|---|---|
| 予測モデル | Chronos-3（Small〜Base） |
| テキストエンコーダ | Qwen3-Embedding-0.6B（初回に自動で取得） |
| 翻訳役の LLM | Bedrock 上の Claude。他社 LLM なら自作 |
| ライブラリ | chronos-forecasting[text] 3.0 以上、pandas |
| インフラ | AWS。夜間のバッチ予測 |
| データ | POS・カートの販売履歴、カレンダー、利用者のメモ |
| 連携 | Shopify API、国内 POS の API か CSV |

## 市場：需要計画は年10%台の成長

| 調査 | 数字 | 範囲 |
|---|---|---|
| Mordor Intelligence | 2025年 46.9億ドル → 2030年 78.2億ドル（年平均 10.78%）。中小企業は 15.86% で最も高い | 世界の需要計画ソリューション |
| Grand View Research | 2033年 117.1億ドル（2025〜2033年の年平均 10.4%） | 同上 |
| IDC Japan（2026年3月、情報通信白書 令和8年版） | 2025年 3,083億円 → 2030年 2兆3,851億円 | 日本の AI プラットフォーム全体 |

日本の需要予測ソフト単体の市場規模は見つかりませんでした。母数の目安は、令和6年経済センサスで卸売業・小売業 964,106 事業所、宿泊業・飲食サービス業 371,131 事業所（2024年6月1日、民営事業所、全規模）です。

狙うのは、このうち POS やカートのデータはあるが予測の専任者がいない、数店舗〜数十店舗の事業者です。

### 競合と実装例

| 企業・サービス | していること | この研究を使うと何が違うか |
|---|---|---|
| Goals「HANZO 自動発注」 | 外食チェーン向け（10店舗規模から100店舗超まで）。曜日・天気・季節に加え、レシピ・レジ・予約と連携して発注量を出す。2026年2月に10億円のデット調達 | 予約データに出ない事情（近所の工事、祭り、改装）を一文で反映でき、小規模・多業種に広げられる |
| ソフトバンク「サキミル」 | 気象と人流で予測する SaaS。料金は非公開 | 天気や人流で捉えられない事情を補える |
| TRYETING「UMWELT」 | ノーコード予測。月額 S/M/L、初期費用は月額3か月分 | 補正を設定でなく文章で行える |
| Prediko（Shopify） | EC 向け。年間 GMV 連動で月$49〜$3,999 | セールや掲載予定を文章で入れられる |
| Nixtla TimeGPT | 開発者向け API。2026年2月に1,600万ドル調達。料金は問い合わせ制 | 本案は現場向けの完成品で、重みが無料 |
| Google TimesFM-3 | 数値の共変量に対応（2026年8月31日発表） | 数値にできない事情を入れられる |
| Salesforce MoiraiAgent | 自然言語の文脈に対応。公開コードは研究用途限定 | Chronos-3 は商用利用できる |

文章で補正する機能を掲げる国内の中小向け製品は、調べた範囲では見つかりませんでした。ただ、重みは誰でも使えるので、既存の事業者も同じ機能を短期間で足せます。

## ビジネスモデル：業種を絞った月額 SaaS

| 型 | 実例 | 支払い |
|---|---|---|
| 規模連動の月額 | Prediko | 年間 GMV に応じて月$49〜$3,999 |
| 店舗単位のクラウドと導入支援 | Goals HANZO | 店舗単位。導入支援で最初は粗利が下がる |
| オープンなモデルと商用 API | Nixtla | 法人が API・セルフホストに払う |

本案は1つ目を軸にします。変動費の中心は翻訳役 LLM の料金で、発表元の試算では Opus 5.5 を翻訳役にすると 1,000予測あたり約$27です。Haiku 系なら下がる見込みですが、金額は確認できていません。

本案の価格は、Prediko の価格帯を根拠にした仮定です。課金単位は1店舗（EC は1ショップ）の月額とし、最低価格を Prediko と同じ月$49 と置きます。1店舗で毎日50品目を予測し、毎回翻訳役を呼ぶ場合は月約1,500予測です。発表元の数字から計算すると翻訳役の費用は月約$40.5 で、$49 の大半を占めます。メモのある日だけ呼ぶなどで原価を下げる必要があります。

立ち上げは次の順です。

1. 業種を1つに絞る（飲食か EC）。
2. 1〜2 か月目に、協力店の CSV で無料診断を行い、日本語メモの効果を測る。
3. 効果が出たら、3〜6 か月目に CSV 取り込みと予測画面だけの MVP を出す。
4. アプリマーケットの無料トライアルから有料化し、POS 連携は後から交渉する。

最初の顧客は、無料診断の協力店から探します。

### 提供の形

- Shopify・国内カートのアプリ。店長が「12/20 からセール」と書くと、SKU ごとの発注目安が変わります。
- POS 連携の Web アプリ。飲食店の店長が毎朝、仕込み量の予測に「近所で祭り」「改装で席数半分」などのメモを足します。
- POS ベンダー向けの、テキスト付き予測 API（ホワイトラベル）。

## 検証：条件付きの go

| 項目 | 判定 | 理由 |
|---|---|---|
| 顧客の課題の強さ | ○ | 外食の自動発注に10億円規模の資金が集まっている |
| 市場規模と成長 | ○ | 需要計画市場は年10%台、中小企業が最も伸びる |
| 競合と差別化 | △ | 国内に同じ機能の製品はないが、重み公開で追いつかれやすい |
| 技術の成熟度（TRL の目安 6） | △ | 数値は自己報告のみ。日本語の効果は不明。追加学習は未提供 |
| 必要な資金と期間 | ○ | OSS と顧客データで、小人数・数か月で MVP の見込み（推定） |
| 規制・法務（個人情報） | △ | メモに個人名が入りうる。Bedrock を呼ぶので委託・越境移転の説明が要る |
| 知財とライセンス | △ | README のバッジが MIT、リンク先が Apache-2.0 と食い違う。学習データと特許は未確認 |
| 販売チャネル | △ | アプリマーケットはすぐ使える。国内 POS は個別交渉 |
| 収益性（単価・継続性） | △ | 月$49〜の低単価で、解約率次第。翻訳役を毎回呼ぶと原価が単価の大半を占める |
| 主なリスクと打ち手 | △ | 既存事業者の追随、日本語で効かないこと、LLM コストと AWS 依存 |

× はありませんが △ が7つあるため、go は条件付きです。最も重い条件は、**日本語のメモで誤差が下がるかを実際の販売データで確かめること**です。発表元の数字は英語の事例とベンチマークのもので、日本語での精度はどの出典にもありません。

- 追随には、業種別のメモ雛形と連携の数で先に進む。
- LLM のコストと AWS 依存には、翻訳役を他社や小さい LLM で自作する。その精度とコストは未公開です。
- 個人情報には、メモに個人名を書かない入力ルールを最初から置く。

発表元の数値の独立検証、競合の価格と今後の機能計画も未確認です。

## まとめ

- 向いているのは、小売・飲食・EC の現場を知り、協力店を数軒持つ小さなチームです。
- 最初は開発より先に、協力店の販売履歴と日本語メモで「外れた日がどれだけ直るか」を測ります。
- 効果が出た業種で 3〜6 か月の MVP を作り、月額で売り始めます。効果が出なければ、翻訳役の自作か撤退を判断します。

## 参考リンク

- [Amazon Science: Introducing Chronos-3](https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language)
- [Hugging Face: amazon/chronos-3](https://huggingface.co/amazon/chronos-3)
- [GitHub: chronos-forecasting README](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/README.md)
- [Let's Data Science](https://letsdatascience.com/blog/amazon-chronos-3-plain-english-forecasts-run-through-bedrock)
- [MarkTechPost](https://www.marktechpost.com/2026/12/05/amazon-chronos-3-time-series-foundation-model/)
- [Mordor Intelligence](https://www.mordorintelligence.com/industry-reports/demand-planning-solutions-market)
- [Grand View Research](https://www.grandviewresearch.com/press-release/global-demand-planning-solutions-market)
- [総務省 情報通信白書 令和8年版](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/text/nd219100.txt)
- [総務省統計局 令和6年経済センサス](https://www.stat.go.jp/data/e-census/2024/pdf/kekka_k.pdf)
- [BRIDGE: Goals の資金調達](https://thebridge.jp/2026/02/goals-raises-1-billion-yen-in-debt-financing-for-hanzo-expansion)
- [ソフトバンク サキミル](https://www.softbank.jp/biz/services/analytics/sakimiru/)
- [BOXIL: UMWELT](https://boxil.jp/mag/a12367/)
- [Prediko 料金](https://www.prediko.io/pricing)
- [Shopify App Store: Prediko](https://apps.shopify.com/prediko?locale=en)
- [Pulse 2.0: Nixtla](https://pulse2.com/nixtla-16-million-raised-for-time-series-intelligence-platform)
- [Nixtla: TimeGPT プラン](https://www.nixtla.io/docs/introduction/timegpt_subscription_plans.md)
- [Google Research: TimesFM-3](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)
- [Salesforce: MoiraiAgent](https://www.salesforce.com/blog/moiraiagent/)
