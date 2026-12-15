---
type: idea
product: ヨミメモ
title: ヨミメモ｜店長の一言で予測を直す Chronos-3 需要予測の事業化
keyword: Chronos-3 需要予測 事業
slug: chronos-3-demand-forecast-saas
date: 2026-12-15
scale: small
level: 中級
description: Amazon の時系列モデル Chronos-3 は、文章で予測を補正できます。この性質を使い、店長のメモで仕込み量や発注量の目安が変わる中小の飲食・小売・EC向け需要予測SaaS「ヨミメモ」を、条件付きで設計しました。
tags: [Chronos-3, 需要予測, 時系列基盤モデル, 飲食, 小売]
org: Amazon Science
stack: [Chronos-3, Qwen3-Embedding-0.6B, Amazon Bedrock（Claude）, chronos-forecasting, AWS, Shopify API]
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
  - https://aws.amazon.com/blogs/machine-learning/transition-your-amazon-forecast-usage-to-amazon-sagemaker-canvas
analysis: runs/2026-12-15/ideas/analysis/chronos3-text-steered-forecast.md
---

> **この記事のポイント**
> - Amazon Science が 2026年12月4日に発表した Chronos-3 は、「近所で祭り」のような文章で時系列予測を補正できるモデルです。
> - 数店舗〜数十店舗の飲食・小売・EC に、店長のメモで仕込み量や発注量の目安が変わる SaaS「ヨミメモ」を月額で売る案です。
> - 重みは Apache 2.0 で、発表元の試算では文章で補正する方式の費用は 1,000予測あたり約$27 です。日本語メモで効くかは未確認です。

## 研究：Chronos-3 は文章で予測を補正できる

Chronos-3 は、Amazon Science が 2026年12月4日のブログ「Introducing Chronos-3: Steering forecasts with natural language」で発表した{{時系列|日ごとの売上のように、時間の順に並んだ数値の列のこと}}の{{基盤モデル|大量のデータで事前に学習し、少しの調整や追加学習なしでも幅広い用途に使えるAIモデルのこと}}です。過去の数値に加えて、祝日や新店舗などの事情を文章で入力できます。

発表元によると、新しい{{ベンチマーク|性能を比べるための共通の問題と採点方法のこと}} fev-text では、文章の文脈を加えると予測誤差が平均約30%減りました。期間の合計などを直接出す部品も加わっています。数値はすべて発表元の自己報告で、調べた範囲では論文も独立した検証も見つかりませんでした。

### なぜ事業になるのか

中小の店の予測は、近所の工事や祭り、改装など、天気にも予約データにも出てこない事情で外れがちです。既存の製品では、こうした事情は人が後から数字を手で直します。Chronos-3 なら、店長が書いた一文がそのまま予測の入力になります。

費用も抑えられます。{{LLM|大量の文章で学習し、文章を読み書きできる大規模言語モデルのこと}}に予測を直させるより、LLM を翻訳役に限るほうが、発表元の比較では約98%安く済みます。

## 技術のしくみ：数字の列とメモが1つの予測になるまで

![店長のメモと販売履歴が、翻訳役 LLM・テキストエンコーダ・Chronos-3 を通って予測になる流れ](fig:how-it-works)

入力は、過去の販売数などの数値の列と、「12/20 から近所で祭り」のような自由なメモです。公開情報の範囲では、次の順に処理されます。

1. 翻訳役の LLM がメモを決まった形の文に書き直す。公式にあるのは、Amazon Bedrock 上の Claude を呼ぶ BedrockTranslator です。
2. {{テキストエンコーダ|文章を、意味を表す数値の並び（ベクトル）に変換するモデルのこと}}がその文を数値の並び（{{埋め込み|文などの意味を、比べたり計算したりできる数値の並びで表したもの}}）に変える。使うのは Qwen3-Embedding-0.6B（約1.2GB、初回に自動で取得）で、{{凍結|学習のあいだモデルの中の数値を変えず、そのまま使うこと}}されています。
3. 小さな{{射影|数値の並びを、別の長さや形の数値の並びに変換する計算のこと}}が、文1つ分の埋め込みを1つのトークンに変える。これが{{前置きトークン|モデルの入力の先頭に付け足す、文脈を表すデータの単位のこと}}で、数値の列のトークンの前に置かれる。
4. 文が指す時点（「12/20 から」なら 12/20 以降）には、二値の{{イベント印|その時点に出来事があるかないかを 1 と 0 で表す目印のこと}}が入る。
5. Chronos-3 の全ての層が、前置きトークンを過去の数値と一緒に参照して、将来の値を出す。
6. {{集約層|任意の期間の合計・最大・最小を、日ごとの予測を足さずに直接出す出力の部品のこと}}が「来週7日間の合計」のような値を出す。

モデルは5種類で、Base（473M）以上は{{GPU|大量の計算を同時に進められる演算装置のこと}}が必要です。文章の補正には翻訳役を呼ぶため、AWS の認証情報が要ります。学習には、合成したイベントから作った定型文が使われています。ここまでが HF のモデルカードと発表元ブログで公開されている仕組みです。

### ここが新しい

Google の TimesFM-3 は、販促や天気のように将来の値が分かっている数値の{{共変量|予測したい値と一緒に入れる、影響しそうな別の数値データのこと}}に対応しています。ただ「改装で席数が半分」のような事情は、人が数字に置き換える必要がありました。

![これまでの予測（数値だけ、外れたら人が手で直す）と Chronos-3（メモを入力に含める）の比較](fig:before-after)

| 比べる点 | これまで | Chronos-3（発表元の自己報告） |
|---|---|---|
| 入れられる情報 | 数値と数値の共変量 | 数値と自由な文章 |
| 文章を加えた効果 | なし | fev-text で誤差 平均約30%減。新しいスーパー 79%減、電力 53%減、クラウド移行 92%減 |
| 期間の合計 | 日ごとの予測を足す | 集約層で直接出す。fev-bench の誤差 最大30%減 |

発表元は、LLM で文章の事情を予測に反映させる3つの方式も比べています。どれも LLM は Opus 5.5 で、上の表の「これまで」（数値だけで予測し人が直す）とは別の比較です。

| 比べる点 | 翻訳役（Chronos-3） | 修正（revision） | 直接（direct） |
|---|---|---|---|
| LLM の仕事 | メモを決まった形の文に直すだけ | Chronos-3 の予測を LLM が直す | LLM が予測値そのものを出す |
| 費用（1,000予測） | 約$27（翻訳役込み） | 約$1,120 | 出典に記載なし |
| 速さ | 修正方式より約12倍速い | 基準 | 出典に記載なし |
| {{skill score|基準の予測と比べ、確率的な予測の誤差（分位点損失）がどれだけ小さいかを表す点数のこと。高いほど良い}} | 59.1 | 62.1 | 61.7 |

LLM には文章を整える仕事だけを任せ、数値の予測は専用モデルに分けた点が費用の差になっています。精度は修正方式より少し下がります。

### 技術スタック

| 層 | 使うもの |
|---|---|
| 予測モデル | Chronos-3（Small〜Base） |
| テキストエンコーダ | Qwen3-Embedding-0.6B |
| 翻訳役の LLM | Bedrock 上の Claude（BedrockTranslator）。他社 LLM なら自作 |
| ライブラリ | chronos-forecasting[text] 3.0 以上、pandas |
| インフラ | AWS。夜間の{{バッチ処理|データをためておき、決まった時間にまとめて処理するやり方のこと}} |
| データ | POS・カートの販売履歴、カレンダー、天気（任意）、利用者のメモ |
| 連携 | Shopify API、国内 POS の API か CSV |

## 市場：需要計画は年10%台の成長

| 調査 | 数字 | 範囲 |
|---|---|---|
| Mordor Intelligence | 2025年 46.9億ドル → 2030年 78.2億ドル（年平均 10.78%）。中小企業セグメントは 15.86% で最も高い | 世界の需要計画ソリューション |
| Grand View Research | 2033年 117.1億ドル（2025〜2033年の年平均 10.4%） | 同上 |
| IDC Japan（2026年3月、情報通信白書 令和8年版） | 2025年 3,083億円 → 2030年 2兆3,851億円 | 日本の AI プラットフォーム全体 |

日本の需要予測ソフトだけの市場規模は見つかりませんでした。顧客の母数の目安は、令和6年経済センサスで卸売業・小売業 964,106 事業所、宿泊業・飲食サービス業 371,131 事業所です（2024年6月1日、民営事業所、全規模）。

狙うのは、{{POS|レジで売れた商品・時刻・金額を記録し、集計できる販売管理のしくみのこと}}やカートのデータはあるのに予測の専任者がいない、数店舗〜数十店舗の事業者です。

### 競合と実装例

| 企業・サービス | していること | この研究を使うと何が違うか |
|---|---|---|
| Goals「HANZO 自動発注」 | 外食チェーン向け。曜日・天気・季節とレシピ・レジ・予約で発注量を出す。2026年2月に10億円の{{デット調達|株を発行せず、借入や社債で資金を集めること}} | 予約に出ない事情（工事、祭り、改装）を一文で反映できる |
| ソフトバンク「サキミル」 | 気象と人流で予測。料金は非公開 | 天気や人流で捉えられない事情を補える |
| TRYETING「UMWELT」 | ノーコード予測。月額 S/M/L | 補正を設定でなく文章で行える |
| Prediko（Shopify） | EC 向け。年間 {{GMV|流通総額。そのサービスを通じて売れた商品の金額の合計のこと}} 連動で月$49〜$3,999 | セールや掲載予定を文章で入れられる |
| Nixtla TimeGPT | 開発者向け API。2026年2月に1,600万ドル調達 | ヨミメモは現場向けの完成品で、重みが無料 |
| Salesforce MoiraiAgent | 自然言語の文脈に対応。公開コードは研究用途限定 | Chronos-3 は商用利用できる |

Amazon Forecast は 2024年7月29日に新規受付を終えました。文章で補正する機能を掲げる国内の中小向け製品は、調べた範囲では見つかりませんでした。

{{重み|学習で決まった、AIモデル内部の数値の集まりのこと}}は誰でも使えるので、既存の事業者も同じ機能を足せます。差別化はメモの雛形、連携の数、入力の習慣で保ちます。

## ビジネスモデル：業種を絞った店舗単位の月額 SaaS

手本は、年間 GMV 連動の月額の Prediko、店舗単位で導入支援も売る Goals HANZO、オープンなモデルと API の Nixtla です。ヨミメモは Prediko 型を軸に、後から API を足します。{{SaaS|ソフトを買い切りでなく、ネット経由で月額などで使う提供の形のこと}}として、1店舗（EC は1ショップ）ごとに課金します。

| プラン（仮の値段） | 対象 | 中身 |
|---|---|---|
| ライト 月$49 相当 | 1店舗、50品目まで | 朝の予測、メモ補正、週合計 |
| スタンダード（未定） | 2〜10店舗 | 店舗の横並び、雛形の共有、POS 連携 |
| API（未定） | POS ベンダー・受託開発会社 | テキスト付き予測の{{ホワイトラベル|自社で作った製品を、他社のブランド名で提供すること}}提供 |

$49 は Prediko の最低価格（年間 GMV 10万ドル未満の事業者向けで、店舗単位ではない）を置いただけです。

変動費の中心は翻訳役の料金です。1品目1日分を1予測と数える仮定で、50品目を毎日、毎回翻訳役を呼ぶと月約1,500予測、発表元の$27 / 1,000予測から計算して月約$40.5 です。メモのある日（月8日とする）だけ呼べば 400予測で約$10.8 です。発表元は「1予測」の数え方を定義していないので、どちらも仮定の上の数字です。

立ち上げは、数店舗の飲食に絞り、協力店の CSV で無料診断をして日本語メモの効果を測るところから始めます。効果が出たら MVP を出し、無料トライアルから有料化します。

## プロダクト：ヨミメモの中身

ここからは、検討メモの事実をもとに筆者が設計した提案で、検証済みの事実ではありません。

### 使う人と場面

想定するのは、2店舗の定食屋の店長です。POS はあり、仕込みと発注は勘で決めています。

| 時刻 | 店長がすること | ヨミメモで起きること |
|---|---|---|
| 前日 23:00 | スマホでメモを1行書く（「明日から駅前で工事、2週間」） | メモを保存 |
| 深夜 2:00 | 何もしない | 夜間バッチで販売履歴を取り込み、メモ付きで予測し直す |
| 朝 8:30 | 予測ボードを見る | 明日のランチ客数と仕込み量、メモで変わった差分を表示 |
| 朝 9:00 | 週の発注を決める | 集約層で出した今週の合計を発注目安として表示 |

EC なら「来週インスタで紹介」と書くと{{SKU|在庫を管理する最小の単位のこと。色やサイズ違いは別のSKU}}ごとの発注目安が変わります。

### 主な機能

| 機能 | 何ができるか | 使う技術 |
|---|---|---|
| 履歴の取り込み | POS の CSV か Shopify から日次・品目ごとの履歴をためる | Shopify API、pandas |
| メモ欄と雛形 | 「工事」「祭り」「改装」「団体予約」などから選び、日付と一言を足す | 業種別の雛形 |
| 個人名の警告 | 人名らしき語を保存前に警告する | ルールベースの入力チェック |
| メモで予測し直す | メモ付きの予測を、メモなしと並べて表示 | 翻訳役 LLM、Qwen3-Embedding-0.6B、Chronos-3 |
| 週合計の発注目安 | 来週7日間の合計と期間中の最大値を出す | Chronos-3 の集約層 |
| 振り返り | 予測と実績の差を表示 | 実績との比較 |

![スマホの予測ボードで、メモ「明日から駅前で工事」によりランチの仕込み量が変わる様子](fig:screen)

### システム構成

![店長のスマホから Web アプリ、夜間バッチ、Bedrock、Chronos-3、データ保存までのつながり](fig:architecture)

- 端末はスマホかPCのブラウザ。夜間バッチで、自社の AWS 環境の Chronos-3 Small を CPU で動かす。
- 外部を呼ぶのは翻訳役（Amazon Bedrock）だけで、送るのはメモの文だけ。履歴と予測は自社のデータベースに置く。

### 提供の形

1. 店長向け Web アプリ。POS の CSV を週1回置く形から始めます。
2. Shopify アプリ。無料トライアルから有料化します。
3. POS ベンダー向けの{{API|ソフト同士がデータをやり取りするための決まった窓口のこと}}。ホワイトラベルで提供します。

### MVP と開発の順番

{{MVP|顧客に価値があるかを確かめるための、必要最小限の機能だけを持つ最初の製品のこと}}は、エンジニア2人と現場を知る1人で、3〜6か月を目安にします（筆者の見積もり）。

| 時期 | 作るもの | 入れないもの |
|---|---|---|
| 0〜2か月 | 協力店3〜5軒の CSV で、メモあり・なしの誤差を比べる仕組み | 画面、課金 |
| 3〜4か月 | CSV 取り込み、メモ欄と雛形、予測ボード、週合計 | POS の API 連携、複数店舗 |
| 5〜6か月 | 振り返り、個人名の入力制限、課金 | API 提供 |
| 7か月以降 | Shopify アプリ、POS 連携、複数店舗、API | |

最初の顧客は無料診断の協力店から探します。効果が出なければ画面を作る前に止められます。

## 検証：条件付きの go

| 項目 | 判定 | 理由 |
|---|---|---|
| 顧客の課題の強さ | ○ | 外食の自動発注に10億円規模の資金が集まる |
| 市場規模と成長 | ○ | 需要計画市場は年10%台、中小企業が最も伸びる（15.86%） |
| 競合と差別化 | △ | 国内に同じ機能の中小向け製品はないが、重み公開で追いつかれやすい |
| 技術の成熟度（{{TRL|技術成熟度レベル。実用にどこまで近いかを1〜9で表す目安で、6は実際に近い環境での実証のこと}} の目安 6） | △ | 数値は自己報告のみ。日本語の効果は不明。{{ファインチューニング|公開済みのモデルを、自社のデータで追加学習して用途に合わせること}}は未提供 |
| 必要な資金と期間 | ○ | OSS と顧客データで、小人数・数か月で MVP の見込み（推定） |
| 規制・法務（個人情報） | △ | メモに個人名が入りうる。Bedrock を呼ぶので委託・越境移転の説明が要る |
| 知財とライセンス | △ | 重みは{{Apache 2.0|商用利用・改変・再配布を認めるオープンソースのライセンスのこと}}。README のバッジは MIT で食い違う。学習データと特許は未確認 |
| 販売チャネル | △ | アプリマーケットはすぐ使える。国内 POS は個別交渉 |
| 収益性（単価・継続性） | △ | 月$49〜の低単価で、解約率次第 |
| 主なリスクと打ち手 | △ | 既存事業者の追随、日本語で効かないこと、翻訳役のコストと AWS 依存 |

× はありませんが △ が7つあり、go は条件付きです。最も重い条件は、**日本語のメモで誤差が下がるかを実際の販売データで確かめること**です。日本語での精度はどの出典にもありません。

- 翻訳役のコストと AWS 依存には、メモのある日だけ呼び、次に小さい LLM や他社 LLM で翻訳役を自作する。自作時の精度とコストは未公開です。
- 個人情報には、保存前の警告を最初から入れる。

## まとめ

- 向いているのは、飲食や小売の現場を知り、協力店を数軒持つ 2〜3人のチームです。
- 最初は開発より先に、協力店の POS データと日本語メモで「外れた日がどれだけ直るか」を測ります。
- 効果が出た業種で MVP を 3〜6か月で作り、出なければ翻訳役の自作か撤退を決めます。

## 参考リンク

- [Amazon Science: Chronos-3](https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language)
- [Hugging Face: chronos-3](https://huggingface.co/amazon/chronos-3)
- [chronos-forecasting README](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/README.md)
- [Let's Data Science](https://letsdatascience.com/blog/amazon-chronos-3-plain-english-forecasts-run-through-bedrock)
- [MarkTechPost](https://www.marktechpost.com/2026/12/05/amazon-chronos-3-time-series-foundation-model/)
- [Mordor Intelligence](https://www.mordorintelligence.com/industry-reports/demand-planning-solutions-market)
- [Grand View Research](https://www.grandviewresearch.com/press-release/global-demand-planning-solutions-market)
- [情報通信白書 令和8年版](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/text/nd219100.txt)
- [令和6年経済センサス](https://www.stat.go.jp/data/e-census/2024/pdf/kekka_k.pdf)
- [BRIDGE: Goals](https://thebridge.jp/2026/02/goals-raises-1-billion-yen-in-debt-financing-for-hanzo-expansion)
- [サキミル](https://www.softbank.jp/biz/services/analytics/sakimiru/)
- [BOXIL: UMWELT](https://boxil.jp/mag/a12367/)
- [Prediko 料金](https://www.prediko.io/pricing)
- [Shopify: Prediko](https://apps.shopify.com/prediko?locale=en)
- [Pulse 2.0: Nixtla](https://pulse2.com/nixtla-16-million-raised-for-time-series-intelligence-platform)
- [Nixtla: TimeGPT プラン](https://www.nixtla.io/docs/introduction/timegpt_subscription_plans.md)
- [Google Research: TimesFM-3](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)
- [Salesforce: MoiraiAgent](https://www.salesforce.com/blog/moiraiagent/)
- [AWS: Amazon Forecast の移行](https://aws.amazon.com/blogs/machine-learning/transition-your-amazon-forecast-usage-to-amazon-sagemaker-canvas)
