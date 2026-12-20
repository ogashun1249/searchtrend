---
type: idea
product: ミナライ
title: ミナライ｜正解データだけで社内専用の推論モデルを作る GARL の事業化
keyword: GARL 推論モデル 事業
slug: commitment-tuning-small-reasoning-model
date: 2026-12-21
scale: small
level: 中級
description: Google Research の GARL は、質問と正解のペアだけで推論モデルを学習できます。この性質から、金融や保険の部門が過去の判定記録から社内専用の小型モデルを作る閉じた環境向け学習ツール「ミナライ」を条件付きで設計しました。
tags: [GARL, 推論モデル, 小型言語モデル, 金融, ファインチューニング]
org: Google Research
stack: [GARL（自前実装）, Qwen3, Gemma 4, Hugging Face TRL, vLLM, 国内GPUクラウド]
sources:
  - https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/
  - https://arxiv.org/abs/2604.25907
  - https://www.grandviewresearch.com/industry-analysis/small-language-model-market-report
  - https://www.marketsandmarkets.com/PressReleases/small-language-model.asp
  - https://www.idc.com/resource-center/press-releases/%E5%9B%BD%E5%86%85ai%E3%82%B7%E3%82%B9%E3%83%86%E3%83%A0%E5%B8%82%E5%A0%B4%E4%BA%88%E6%B8%AC%E3%82%92%E7%99%BA%E8%A1%A8/
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/pdf/n2190000.pdf
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/html/nd112220.html
  - https://venturebeat.com/ai/you-can-now-fine-tune-your-enterprises-own-version-of-openais-o4-mini-reasoning-model-with-reinforcement-learning
  - https://techcrunch.com/2025/06/25/rubrik-acquires-predibase-to-accelerate-adoption-of-ai-agents/?rand=23331
  - https://predibase.com/pricing
  - https://investors.coreweave.com/news/news-details/2025/CoreWeave-to-Acquire-OpenPipe-Leader-in-Reinforcement-Learning/default.aspx
  - https://atmarkit.itmedia.co.jp/ait/articles/2510/23/news048.html
  - https://enterprisezine.jp/news/detail/22706
  - https://github.com/huggingface/trl
  - https://huggingface.co/Qwen/Qwen3-0.6B-Base
  - https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html
analysis: runs/2026-12-21/ideas/analysis/commitment-tuning-garl.md
---

> **この記事のポイント**
> - Google Research が 2026年12月4日に発表した GARL は、推論過程の注釈なしに「質問と正解」だけで推論モデルを学習する手法です。
> - 銀行・保険・製造・自治体の部門が、過去の判定記録から社内専用の小型推論モデルを作る学習ツール「ミナライ」を、閉じた環境向けに売る案です。
> - FinQA と Qwen 3 0.6B、q=0.75 の条件では、答えの20%を入れ替えても低下は相対3%以内でした。土台のモデルと学習ライブラリは Apache 2.0 で揃います。コードは未公開です。

## 研究：推論過程の注釈なしで推論モデルを育てる

Google Research は 2026年12月4日、ブログ「Commitment tuning: Training reasoning models without annotated rationales」（論文 arXiv:2604.25907）で GARL を発表しました。

{{推論モデル|答えの前に、途中の考え（推論過程）を文章で書き出してから答えるAIモデルのこと}}の作り方は主に2つです。人が書いた推論過程を手本にする{{SFT|正解の文章を手本として見せ、同じように書くよう調整する教師ありの学習のこと}}と、答えの正誤を報酬にする{{強化学習|試した結果に点数を付け、点数が上がる行動を増やすように学ぶ方法のこと}}です。GARL はこの2つを1つのつまみ q（0〜1）でつなぎ、入力と正解のペアだけで1段階で学習します。

実験は Qwen 3 0.6B、8B、Gemma 4 E4B と、{{FinQA|金融の決算資料の数値から答えを計算させる質問応答データのこと}}など3つの質問応答データで行われました。手本もプロンプトの工夫もない条件では、従来の{{GRPO|同じ問題を何回も解かせ、平均より良い答えを強めるように学ぶ強化学習の一種のこと}}は9通りすべてで正解率0のままでした。GARL は q を適切に選ぶと、ここから抜け出しました。

### なぜ事業になるのか

企業には過去の審査結果など「質問と正解」の記録が多くありますが、なぜその答えかの根拠はたいてい残っていません。

自社向けに育てるには、これまで根拠を人が書き足すか、正誤を採点する{{報酬関数|モデルの答えに何点を付けるかを決めるプログラムのこと}}を作る必要がありました。GARL ならどちらも要らず、記録に入力ミスが混ざっても崩れにくい性質があります。

## 技術のしくみ：正解の当たりやすさで重みを変える

![質問と正解のペアから、推論のサンプリング、正解の確率の計算、q による重み付けを経てモデルが更新される流れ](fig:how-it-works)

入力は質問 x と正解 y の組だけです。学習の1回分は次の順に進みます。

1. 今のモデルに、質問 x への推論過程 z を何本か書かせる。
2. 推論過程を{{周辺化|途中の推論過程をすべて足し合わせ、正解に至る確率だけを残すこと}}した正解の確率 p を、サンプルした推論から見積もる。「各推論のあとの正解の確率を平均する」は筆者の解釈で、細部は論文本文で要確認です。
3. その確率 p を Tsallis の{{q 対数|普通の対数を q というつまみで曲げた関数のこと。q で確率の小さい例の重みが変わる}}に通して損失にする。q=0 なら正誤を報酬にする強化学習と同じ形になる。q=1 は推論過程を周辺化した正解の対数尤度で、根拠つきの SFT はこの下界を最大化している。
4. 勾配は p の −q 乗で強まり、当たりにくい難問ほど大きく効く。

p の −q 乗から計算すると（筆者の計算）、p=0.01 の難問では q=0.75 で重みは約32倍、q=0 なら1倍です。正解の確率はモデル自身から出すので、外部の採点器は要りません。

### ここが新しい

従来は強化学習の前に SFT を挟むのが普通でした。正解率がほぼ0の{{cold start|学習の始めに、モデルがほとんど正解を出せない状態のこと}}では、報酬がずっと0で学習が進まないからです。

![従来の SFT と強化学習の2段階と、GARL の1段階の違い](fig:before-after)

| 比べる点 | 従来（SFT＋GRPO など） | GARL |
|---|---|---|
| 必要なデータ | 推論過程の手本か報酬関数 | 質問と正解のペアだけ |
| 手本なしの cold start | 素の GRPO は全条件で正解率0 | Qwen 3 0.6B は q≥0.75、8B は q=0.85、Gemma 4 E4B は q=0.5〜0.75 で抜けた |
| 工夫した GRPO との差（{{majority vote@16|16回答えさせ、多数決で選んだ答えの正解率のこと}}） | 基準 | Qwen 0.6B +1.5〜2.0pt、Qwen 8B +3.7〜6.9pt、Gemma +2.8〜29.7pt |
| 答えの20%を入れ替え（FinQA、Qwen 0.6B） | q=1 では {{pass@1|1回だけ答えさせたときの正解率のこと}}が 21.9→15.6（相対29%低下） | q=0.75 ではどの指標も相対3%以内の低下 |

数値はブログによります。q が大きいと早く抜けますが誤りも覚えやすく、小さいと逆になります。**FinQA と Qwen 3 0.6B の条件で、q=0.75 では20%の誤りが混ざっても低下は相対3%以内でした**。

気になるのは、誤りへの強さの実験が1データ・1モデル・q 2値だけ（一部の結果だけ3シード）で、ほかの結果の多くは単回の実行である点です。抜け出せる q もモデルとデータで変わり、ブログはその境目が固定の学習予算に依存すると断っています。検証用データで q を選ぶ手間が残ります。

### 技術スタック

| 層 | 使うもの |
|---|---|
| ベースモデル | Qwen3 0.6B〜8B、Gemma 4 E4B など（どちらも Apache 2.0）。日本語用に国産の小型モデルも候補 |
| 学習 | PyTorch と TRL（Apache-2.0）の上に GARL の損失を自前実装、{{LoRA|モデル全体ではなく、追加した小さな部品だけを学習させて計算を減らす方法のこと}} |
| サンプリング | {{vLLM|言語モデルの文章生成を高速に行うオープンソースの推論エンジンのこと}} |
| 計算資源 | 学習は GPU 1〜8基（A100、H100、L40S）、推論は GPU 1基か CPU |
| データと運用 | 質問と正解のペア、照合ルール、マスキング、pass@k 評価、監査ログ |

## 市場：小型言語モデルと国内 AI システム

小型言語モデル（{{SLM|パラメータ数が少なく、手元のサーバーや端末でも動かしやすい言語モデルのこと}}）の市場は、調査会社で数字が大きく違います。

| 調査 | 範囲 | 数字 |
|---|---|---|
| Grand View Research | 世界の SLM（技術・展開形態・用途の区分） | 2023年 78億ドル → 2030年 207億ドル（年平均 15.1%） |
| MarketsandMarkets | 世界の SLM（区分に学習・ファインチューニングのサービスとカスタムモデル開発サービスを含む） | 9.3億ドル → 54.5億ドル（年平均 28.7%。基準年は 2024→2030年と 2025→2032年が混在） |
| IDC Japan | 国内 AI システム（支出額、生成 AI 以外も含む） | 2024年 1兆3,412億円 → 2029年 4兆1,873億円（年平均 25.6%） |

SLM の2社の数字は約8倍違います（基準年が違う数字どうしの比です）。区分の違いと見られますが、断定はできません。IDC Japan の数字は総務省の情報通信白書（令和7年版）にも載っています。白書では、生成 AI を使う方針の日本企業は 2024年度 49.7%（令和7年版）から 2025年度 68.9%（令和8年版）に増えました。導入の懸念は「効果的な活用方法がわからない」が最多です（令和7年版）。

狙うのは、根拠のない「質問と正解」の記録を持ち、機密でクラウドに出せず、答えが短く照合できる業務（数値計算、分類、可否判定）の部門です。入口は FinQA に近い金融で、保険の査定、製造の不具合分類、自治体の窓口判定が続きます。この範囲の金額は調査が見つからず、置いていません。

### 競合と実装例

| 企業・サービス | していること | この研究を使うと何が違うか |
|---|---|---|
| OpenAI Reinforcement Fine-Tuning | o4-mini を強化学習で調整。学習1時間100ドル、採点器が必要（2025年5月） | データは外へ出て重みも残らない。GARL は採点器なしで社内に置ける |
| Predibase（2025年6月 Rubrik が買収） | 調整と推論の基盤、GRPO も提供。推論は A10G 1基 2.60ドル/時から | GRPO は報酬設計が要り、cold start で進まないことがある |
| OpenPipe（2025年9月 CoreWeave が買収） | エージェントの強化学習基盤 | 閉じた環境の判定モデルは主眼でない |
| NTT tsuzumi 2 | 30B、オンプレ向け（2025年10月提供開始） | 大型案件向け。GARL なら 0.6B〜8B を小さな部門でも作れる |
| ELYZA Works | 業務 AI アプリ作成、月980円から | アプリの層で、連携先の候補 |
| Hugging Face TRL | SFT や GRPO の学習部品（無料） | 人材が要る。q 選びと評価ごと引き受けられる |

弱点は、損失関数の工夫なので誰でも実装できることです。差別化の本体は、日本語の業務データの整備、閉じた環境、運用支援の組み合わせになります。

## ビジネスモデル：PoC から再学習の月額へ

手本は、Predibase の VPC 展開の見積販売、OpenAI RFT の学習時間課金、tsuzumi 2 のオンプレ提供です。払うのは顧客の DX 推進部門か業務部門で、金額はすべて仮の値段です。

| プラン | 中身 | 仮の値段 |
|---|---|---|
| 再現 {{PoC|本格導入の前に、小さな範囲で効果が出るかを試す検証のこと}} | 1業務のデータ整理、q の探索、従来法との比較 | 1件 300万円 |
| 学習ツール年額 | 管理画面と学習エンジンを顧客の環境に設置 | 年 600万円 |
| 再学習と保守 | 四半期ごとの再学習、評価、監査ログの点検 | 月 30万円 |

立ち上げは、(1) 公開データでの再現と日本語での確認、(2) 金融か保険で PoC を2〜3件、(3) q の探索の自動化とツール化、(4) 再学習と推論の月額契約、の順です。初期は受託が多く粗利は低めです。

## プロダクト：ミナライの中身

### 使う人と場面

想定するのは地方銀行の審査部の調査役です。決算書の指標計算と要確認かの一次判定を毎日こなしますが、判定表の根拠の欄はほぼ空です。

| 時期 | 調査役がすること | ミナライで起きること |
|---|---|---|
| 1週目 | 判定表を CSV で入れる | 列の対応づけ、マスキング、検証用データの切り出し |
| 2週目 | 待つ | 夜間に q=0.5、0.75、0.85 で学習し、抜け出しを記録 |
| 3週目 | 比較レポートを見て q を選ぶ | 選んだモデルを社内の推論サーバーに配置 |
| 4週目以降 | 稟議システムで案件を開く | 推論過程つきの一次判定が出て、調査役が確認して確定 |

### 主な機能

| 機能 | 何ができるか | 使う技術 |
|---|---|---|
| データ取り込み | CSV の列を質問と正解に割り当て、個人情報を伏せる | 列推定、マスキング |
| 誤り混入テスト | 正解の一部を入れ替え、q ごとの崩れ方を見る | ブログの20%入れ替え実験の手順 |
| q の探索と比較 | 候補の q で並行して学習し、従来の GRPO とも比べる | GARL の損失、TRL、vLLM、pass@k |
| 判定 API | 社内システムに答えと推論過程を返す | 社内の推論サーバー |
| 監査ログ | どの版のモデルがどう答えたかを残す | 版管理、ログ保存 |

![q の候補ごとの学習結果と、誤り混入テストの結果を並べた管理画面の表示例](fig:screen)

### システム構成

![顧客のネットワーク内に学習エンジンと推論サーバーを置き、外部へはデータを出さない構成](fig:architecture)

管理画面、学習エンジン、推論サーバーは顧客の GPU サーバーか国内のプライベートクラウドに置き、外から入るのはベースモデルと更新だけです。

### 提供の形

主力は、Web の管理画面と顧客の GPU サーバーに置く学習エンジンの組み合わせです。次に、稟議・査定・問い合わせのシステムに組み込む判定 API を足します。端末に載せる小型版は、性能が未検証のため後回しにします。

### 応用と取り入れ方

| 応用先 | 中身 | 根拠 |
|---|---|---|
| 金融の数値計算 | 決算書の指標計算など、答えが数値1つで照合できる業務 | 検証データの FinQA は金融の数値推論（ブログ） |
| 社内の質問応答 | 規程や手順書をまたぐ一次回答 | 検証データの HotPotQA と MuSiQue は複数文書をまたぐ質問応答（ブログ） |

どちらも、答えが短く照合ルールで正誤を決められる正解があれば学習できる、という性質に沿います。保険の支払い可否や工場の不具合分類のような分類・可否判定は、論文では未検証の仮説です。

既存の製品には、ファインチューニング基盤への「報酬関数なしの学習」の追加や、問い合わせ SaaS への判定機能として取り入れられます。

手元で試すなら、Qwen3-0.6B-Base と GRPOTrainer を含む TRL を土台に、損失を論文から書きます。FinQA を使えばブログの数値と比べられます。

世界の技術革新の中では、手本の推論も採点器もなしに、手持ちの正解データで推論モデルを育てる方向の研究です。

### MVP と開発の順番

最初の 3〜6 か月は、エンジニア2〜3人とクラウドの GPU 時間借りで作ります。検討メモの見込みは数百万〜数千万円規模です。

| 入れる | 入れない |
|---|---|
| GARL の自前実装と FinQA での再現 | 端末向けの軽量化 |
| CSV 取り込み、マスキング、q の探索、比較レポート | 稟議システムとの個別連携、自動の再学習 |
| 1業務分の判定 API | 複数部門の権限管理 |

最初の1か月は再現だけに使い、「素の GRPO は0、GARL は抜ける」が出なければ撤退を考えます。最初の顧客は地方銀行や保険会社の DX 推進部門に直接当たり、PoC が2件通ったら SIer や通信系の販売パートナーを探します。

## 検証：条件付きの go

| 項目 | 判定 | 理由 |
|---|---|---|
| 顧客の課題の強さ | △ | 生成 AI を使う方針の企業は68.9%。根拠の欠如を課題とする統計はなく、PoC で確かめる |
| 市場規模と成長 | ○ | 国内 AI システムは年平均25.6%（IDC Japan）、SLM は年平均15.1〜28.7% |
| 競合と差別化 | △ | 正解ペアだけ・閉じた環境・日本語支援の組み合わせに余地。手法は真似されやすい |
| 技術成熟度レベル（Technology Readiness Level） | △ | レベル3〜4 相当（研究室での実証）。公開 QA 3種と3モデルのみ、コード未公開 |
| 必要な資金と期間 | ○ | 小型モデルとオープンソースで、数か月・GPU 時間借りで始められる（金額は目安） |
| 規制・法務 | △ | 個人情報保護法の利用目的と委託の整理、業界のセキュリティ基準への対応が要る |
| 知財とライセンス | △ | Qwen3、Gemma 4、TRL は Apache 2.0。GARL は自前実装、Google の特許出願の有無は未確認 |
| 販売チャネル | △ | 直販の PoC から。SIer や通信系の提携販売に入れるかが条件 |
| 収益性（単価・継続性） | △ | 時間課金と推論ホスティングの実例あり。初期は受託が多い |
| 主なリスクと打ち手 | △ | 下の3点 |

- 大手に手法が取り込まれる。価値の中心をデータ整備、評価、運用に置く
- 実務で効かない。再現と日本語での検証を最初の関門にする
- 小型モデルの上積みが小さい（Qwen 0.6B で +1.5〜2.0pt）。主力は 8B 級にし、0.6B は端末用に限る

## まとめ

- 機械学習のエンジニアが2〜3人いれば、FinQA と Qwen3-0.6B-Base で GARL を再現するところから始められます。
- 再現できたら日本語の公開 QA データで従来法と比べ、差が出なければ撤退します。
- 差が出たら、判定記録を持つ地方銀行や保険会社に1業務の PoC を持ちかけます。
- 少人数で始める別の案は[ヨミメモ｜店長の一言で予測を直す Chronos-3 需要予測の事業化](/ideas/chronos-3-demand-forecast-saas)です。

## 参考リンク

- [Google Research Blog: Commitment tuning](https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/)
- [arXiv:2604.25907](https://arxiv.org/abs/2604.25907)
- [Grand View Research: SLM 市場](https://www.grandviewresearch.com/industry-analysis/small-language-model-market-report)
- [MarketsandMarkets: SLM 市場](https://www.marketsandmarkets.com/PressReleases/small-language-model.asp)
- [IDC Japan: 国内AIシステム市場予測](https://www.idc.com/resource-center/press-releases/%E5%9B%BD%E5%86%85ai%E3%82%B7%E3%82%B9%E3%83%86%E3%83%A0%E5%B8%82%E5%A0%B4%E4%BA%88%E6%B8%AC%E3%82%92%E7%99%BA%E8%A1%A8/)
- [総務省 情報通信白書 令和7年版 PDF](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/pdf/n2190000.pdf)
- [総務省 情報通信白書 令和8年版](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html)
- [総務省 情報通信白書 令和7年版](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/html/nd112220.html)
- [VentureBeat: o4-mini の RFT](https://venturebeat.com/ai/you-can-now-fine-tune-your-enterprises-own-version-of-openais-o4-mini-reasoning-model-with-reinforcement-learning)
- [TechCrunch: Rubrik が Predibase を買収](https://techcrunch.com/2025/06/25/rubrik-acquires-predibase-to-accelerate-adoption-of-ai-agents/?rand=23331)
- [Predibase Pricing](https://predibase.com/pricing)
- [CoreWeave: OpenPipe の買収](https://investors.coreweave.com/news/news-details/2025/CoreWeave-to-Acquire-OpenPipe-Leader-in-Reinforcement-Learning/default.aspx)
- [@IT: tsuzumi 2](https://atmarkit.itmedia.co.jp/ait/articles/2510/23/news048.html)
- [EnterpriseZine: ELYZA Works](https://enterprisezine.jp/news/detail/22706)
- [Hugging Face TRL](https://github.com/huggingface/trl)
- [Qwen3-0.6B-Base](https://huggingface.co/Qwen/Qwen3-0.6B-Base)
- [Google Open Source Blog: Gemma 4 と Apache 2.0](https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html)
