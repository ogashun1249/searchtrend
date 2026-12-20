# commitment-tuning-garl 事業性の検討

- 研究: Commitment tuning: Training reasoning models without annotated rationales (GARL)（Google Research、ブログ 2026-12-04）
- 一次情報: https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/ / 論文 arXiv:2604.25907 https://arxiv.org/abs/2604.25907
- 判定: **go（条件付き）**、規模: **small**

## 1. 研究の中身

- 何が新しいか: Tsallis の q 対数で損失の族（J_Q）を作り、1つのパラメータ q（0〜1）で RLVR（q=0）と「推論過程を周辺化した正解の対数尤度」（q=1、根拠つき SFT はこの下界を最大化）のあいだを連続に動かす。q を決めると、成功確率の −q 乗で難しい例の勾配を強める。これを1段階で行うのが GARL で、**入力と正解のペアだけ**（推論過程の注釈なし）で学習する。論文の要約では、注釈つき根拠も外部の検証器も使わずに固定の q で最適化するとしている（https://arxiv.org/abs/2604.25907）。
- 理論上の主張: q が大きいと cold start（初期の正解率がほぼ0）から早く抜けるがラベルの誤りを覚えやすく、q が小さいと誤りに強いが抜けるのが遅い。だから中間の q を1つ選べば、SFT や別の報酬ウォームアップを挟まずに済む（ブログ）。
- 実証（ブログの数値。https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/ ）:
  - モデル: Qwen 3 0.6B、Qwen 3 8B、Gemma 4 E4B。データ: FinQA、HotPotQA、MuSiQue（テキストの質問応答）。
  - プロンプトも根拠もない cold start では、素の GRPO は3モデル×3ベンチマークすべてで正解率0。GARL は Qwen 3 0.6B で q≥0.75、Qwen 3 8B で q=0.85、Gemma 4 E4B で q=0.5〜0.75 から抜けた。
  - プロンプトと報酬設計を加えた GRPO と比べ、majority vote@16 で +1.5〜+2.0pt（Qwen 0.6B）、+3.7〜+6.9pt（Qwen 8B）、+2.8〜+29.7pt（Gemma 4 E4B）。
  - ラベル誤り（FinQA、Qwen 0.6B、答えの20%を入れ替え）: q=1 では pass@1 が 21.9→15.6（相対29%低下）、q=0.75 ではどの指標も相対3%以内の低下。
- 限界（ブログから読み取れるもの）: 検証はテキスト QA と3モデルだけ。誤りへの強さの実験は1データ・1モデル・q 2値で、単回の実行も含む。抜け出せる q の閾値はモデルとデータで変わり、選ぶには検証用データが要る。小型モデルでの上積みは Qwen 0.6B では数ポイントにとどまる。
- ライセンス・特許・コード: ブログにも arXiv ページにもコードの公開とライセンスの記載はない（上記2つの URL を確認）。特許出願の有無は確認できなかった。一方、実験に使われた土台はどれも商用利用しやすい。Qwen3-0.6B は Apache 2.0（https://huggingface.co/Qwen/Qwen3-0.6B-Base ）、Gemma 4 は Apache 2.0（https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html ）、学習ライブラリの Hugging Face TRL は Apache-2.0 で GRPOTrainer を含む（https://github.com/huggingface/trl ）。手法は論文から自前で実装する前提になる。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 2023年 78億ドル → 2030年 207億ドル（CAGR 15.1%、2024〜2030） | 世界の小型言語モデル（SLM）市場。技術・展開形態・用途・地域で区分 | Grand View Research https://www.grandviewresearch.com/industry-analysis/small-language-model-market-report |
| 9.3億ドル → 54.5億ドル（CAGR 28.7%。ページ内で基準年が 2024→2030 と 2025→2032 で食い違う） | 世界の SLM 市場。区分に「モデルの学習・ファインチューニングのサービス」「カスタムモデル開発サービス」を含む | MarketsandMarkets https://www.marketsandmarkets.com/PressReleases/small-language-model.asp |
| 2024年 1兆3,412億円（前年比56.5%増）→ 2029年 4兆1,873億円（CAGR 25.6%） | 国内 AI システム市場（支出額）。生成 AI 以外の予測・認識系 AI も含む | IDC Japan https://www.idc.com/resource-center/press-releases/%E5%9B%BD%E5%86%85ai%E3%82%B7%E3%82%B9%E3%83%86%E3%83%A0%E5%B8%82%E5%A0%B4%E4%BA%88%E6%B8%AC%E3%82%92%E7%99%BA%E8%A1%A8/ 、総務省 情報通信白書（令和7年版）にも同じ数字 https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/pdf/n2190000.pdf |

- 2つの調査会社の SLM 市場の数字は約8倍違う。Grand View は SLM を使う側の売上まで広く含み、MarketsandMarkets は学習・開発サービスなどに絞っているためと見られる（範囲の違いは各ページの区分による。理由の断定はできない）。
- 需要の裏づけ: 生成 AI を積極的にまたは限定して使う方針の日本企業は 2024年度 49.7% → 2025年度 68.9%（大企業 74.0%、中小企業 58.1%）（https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html 、https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/html/nd112220.html ）。導入の懸念は「効果的な活用方法がわからない」が最多、次いで「社内情報の漏えい等のセキュリティリスク」「ランニングコスト」「初期コスト」（r07 同ページ）。
- SAM（言葉での絞り込み）: 日本の企業・自治体のうち、(a) 過去の問い合わせ回答・審査結果・判定記録など「質問と正解」の形のデータを持つが、なぜその答えかの根拠は記録されていない、(b) 機密性のためクラウドの大型モデルに出したくない、または API 費用を抑えたい、(c) 答えが短く照合できる業務（数値計算・分類・可否判定・文書からの抽出）、の3つを満たす部門向けの「小型推論モデルの作成と運用」。金融（FinQA が金融の数値推論であることと相性がよい）、保険の査定、製造の不具合分類、自治体の窓口判定などが入口。数字は作らない。

## 3. 競合と実装例

| 名前 | 提供形態・規模 | この研究を使うと何が違うか |
|---|---|---|
| OpenAI Reinforcement Fine-Tuning | o4-mini を RL で調整。学習1時間100ドル、採点関数かモデル採点器の定義が必要、データ共有で50%割引（2025-05-08）https://venturebeat.com/ai/you-can-now-fine-tune-your-enterprises-own-version-of-openais-o4-mini-reasoning-model-with-reinforcement-learning | 重みは手元に残らず、データを OpenAI に送る。GARL は採点器を作らず正解ペアだけで学習し、Apache 2.0 の小型モデルを社内に置ける |
| Predibase（2025-06 Rubrik が買収、報道で1〜5億ドル、調達額2,800万ドル超） | OSS モデルのファインチューニングと推論基盤。GRPO による RFT も提供。推論は A10G 1基 2.60ドル/時から、VPC 展開は見積 https://techcrunch.com/2025/06/25/rubrik-acquires-predibase-to-accelerate-adoption-of-ai-agents/?rand=23331 、https://predibase.com/pricing | GRPO は報酬関数の設計が要り、cold start では正解率0のまま進まないことがある（ブログの実験）。GARL は報酬設計なしで抜け出せる。日本語・日本の業務・国内サポートは手薄 |
| OpenPipe（2025-09 CoreWeave が買収） | RL でエージェントを学習させる基盤と OSS の ART https://investors.coreweave.com/news/news-details/2025/CoreWeave-to-Acquire-OpenPipe-Leader-in-Reinforcement-Learning/default.aspx | エージェント向けで米国の GPU クラウドに寄る。日本企業の閉じた環境での QA 判定モデルづくりは主眼でない |
| NTT tsuzumi 2 | 30B、40GB 以下の GPU 1基を想定、金融・医療・公共の知識を事前強化、オンプレで機微情報（2025-10-20 提供開始）https://atmarkit.itmedia.co.jp/ait/articles/2510/23/news048.html | 大手 SIer 経由の大型案件向け。GARL なら 0.6B〜8B の更に小さいモデルを、顧客の正解データだけで作れ、小規模な部門でも試せる |
| ELYZA Works | 業務 AI アプリを日本語で作るツール、1アカウント月980円から（2025-09-09）https://enterprisezine.jp/news/detail/22706 | アプリ作成の層で、顧客固有の推論モデルを学習する層ではない。競合というより連携先の候補 |
| Hugging Face TRL（OSS、Apache-2.0） | SFT・GRPO などのトレーナー https://github.com/huggingface/trl | 無料だが、使いこなす人材が要る。日本企業の最多の懸念は「効果的な活用方法がわからない」（総務省 r07）。GARL の q 選びと評価を含めて運用ごと請け負う余地がある |

- 誰が、なぜ既存のものでは足りないのか: 日本の金融・保険・製造・自治体の部門で、(1) 機密データを海外クラウドの学習に出せない（総務省 r07 で「情報漏えい等のセキュリティリスク」が懸念の上位）、(2) 根拠の注釈を作る人手も、RL の報酬関数を書く人材もない（同「効果的な活用方法がわからない」が最多）、(3) 業務記録に入力ミスなどの誤りが混ざる、という顧客。OpenAI RFT はデータを外に出し採点器も要る。Predibase・OpenPipe は米国の大手に買収され日本の中堅向けの手厚い支援は期待しにくい。tsuzumi 2 は 30B で大型案件向け。GARL は「正解ペアだけ」「20% の誤りでも相対3%以内の低下」（ブログ）という点で、この顧客の条件に合う。
- 弱いところ（楽観しない点）: 手法は損失関数の工夫で、論文を読めば誰でも実装できる。大手（Google 自身の Vertex AI など）が取り込めば差は消える。差別化の本体は手法ではなく「日本語の業務データ・閉じた環境・運用支援」の組み合わせになる。また、大型モデルで根拠を合成して SFT する方法（蒸留）が代替になるが、それには機密データを大型モデルに通す必要がある。

## 4. ビジネスモデル

1. 受託＋プロダクト化（PoC 受託→自社ツール化）: 実例は Predibase がファインチューニング基盤を VPC 展開で見積販売していた形（https://predibase.com/pricing ）。誰が払う: 顧客企業の DX・業務部門。PoC（データ整理、q の探索、評価）で一時金、成功後にモデル更新の年間契約。粗利: 当初は人件費が大半で低いが、データ整備・評価・学習を道具化すると上がる。
2. 学習時間の従量課金: 実例は OpenAI RFT の学習1時間100ドル（https://venturebeat.com/ai/you-can-now-fine-tune-your-enterprises-own-version-of-openais-o4-mini-reasoning-model-with-reinforcement-learning ）。小型モデルなら GPU 原価が小さく、時間単価との差が粗利になる。
3. オープンウェイト＋商用サポート／推論ホスティング: 実例は Predibase のプライベート推論（A10G 1基 2.60ドル/時、https://predibase.com/pricing ）や tsuzumi 2 のオンプレ提供（https://atmarkit.itmedia.co.jp/ait/articles/2510/23/news048.html ）。作ったモデルを顧客の環境に置き、保守・再学習を月額で受ける。継続収入の柱。

- 立ち上げの順番: (1) 公開ベンチマーク（FinQA 等）で GARL を再現し、日本語の公開 QA データでも効くか確かめる → (2) 金融・保険など1業界で PoC 2〜3件 → (3) データ整理・q 探索・評価を自動化した学習ツールにする → (4) オンプレ／国内クラウドでの再学習＋推論の月額契約に移す。具体的な価格は実例の他社価格以外に根拠がないため、ここでは決めない。

## 5. 提供の形

1. 閉じた環境向けの学習ツール（Web 管理画面＋顧客の GPU サーバかプライベートクラウドに置く学習エンジン）: 銀行・保険の業務企画部門が、過去の審査結果や照会回答の CSV を入れ、自部門専用の小型推論モデルを作る。
2. 既存システムへのプラグイン（API）: 社内問い合わせシステムやワークフロー（稟議・査定）に、作った小型モデルを判定・下書き用の API として組み込む。担当者は答えと推論過程を見て最終判断する。
3. エッジ・端末向けの小型モデル: Qwen 3 0.6B や Gemma 4 E4B の大きさなら現場の端末に載せられる可能性がある。工場の不具合分類や点検記録の判定など、ネットに出せない現場での利用。性能が足りるかは未検証。

## 6. 技術スタック

- ベースモデル: Qwen3（0.6B〜8B、Apache 2.0）、Gemma 4（E4B など、Apache 2.0）。日本語性能が要るなら国産の小型モデルも候補（ライセンスは個別確認）。
- 学習: PyTorch、Hugging Face Transformers／TRL（Apache-2.0）の上に GARL の損失を自前実装。LoRA 等の軽量調整、vLLM などでのサンプリング高速化。
- 計算資源: 学習は GPU 1〜8基（A100/H100/L40S クラス）を国内クラウドかオンプレで。推論は GPU 1基か CPU／端末。
- データ: 顧客の質問・正解ペア、検証用の分割、正解の照合ルール（数値・選択肢・抽出文字列）。個人情報のマスキング。
- 評価・運用: pass@k・majority vote の評価、q の探索、モデルの版管理、推論過程のログ（監査用）。

## 7. 規模の分類

**small**。土台のモデルと学習ライブラリが Apache 2.0 で揃い、論文の実験も 0.6B〜8B の小型モデルなので、数人と GPU 数基（クラウド時間借り）で数百万〜数千万円規模の MVP が作れる。工場・専用チップ・規制当局の認可は要らない。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 日本企業の生成 AI 活用は 68.9% まで広がり、懸念の上位は活用方法・セキュリティ・コスト。ただし「根拠の注釈がないこと」自体を課題として挙げる統計はなく、PoC で確かめる必要 | https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html 、https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/html/nd112220.html |
| 市場規模と成長 | ○ | 国内 AI システム市場は CAGR 25.6%（2024〜2029）、SLM 市場は CAGR 15.1%〜28.7%（調査会社で差） | IDC Japan、Grand View Research、MarketsandMarkets（上表） |
| 競合と差別化 | △ | 既存は OpenAI RFT（外部クラウド、採点器が要る）、Predibase・OpenPipe（米大手傘下）、tsuzumi 2（30B・大型案件）、TRL（人材が要る）。「正解ペアだけ・誤りに強い・閉じた環境・日本語の運用支援」の組み合わせで日本の中堅部門に余地はあるが、手法自体は真似されやすい | 3章の各 URL |
| 技術の成熟度（TRL の目安） | △ | TRL 3〜4 相当（研究室での実証）。公開 QA 3種・3モデルのみ、単回実験あり、コード未公開。日本語・実業務データでの効果は未確認 | https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/ |
| 必要な資金と期間 | ○ | 小型モデルと OSS で、再現と PoC まで数か月・GPU 時間借りで始められる（金額の出典はなく目安） | https://github.com/huggingface/trl |
| 規制・法務 | △ | 顧客データでの学習は個人情報保護法の利用目的・委託の整理が要る。金融・自治体は各業界のセキュリティ基準への対応が要る。医療機器・電波法・輸出管理は通常該当しない | 空 |
| 知財とライセンス | △ | ベースモデル（Qwen3、Gemma 4）と TRL は Apache 2.0 で商用可。GARL のコードは未公開で自前実装が要る。Google の特許出願の有無は確認できず、事業化前に調査が必要 | https://huggingface.co/Qwen/Qwen3-0.6B-Base 、https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html 、https://arxiv.org/abs/2604.25907 |
| 販売チャネル | △ | 直販の PoC から始めるのが現実的。ELYZA が KDDI グループとのパートナー販売を掲げるように、国内は SIer・通信系との提携が主流で、そこに入れるかが条件 | https://enterprisezine.jp/news/detail/22706 |
| 収益性（単価・継続性） | △ | 学習の時間課金（OpenAI RFT 100ドル/時）や推論ホスティング（Predibase 2.60ドル/時〜）の実例はある。再学習・保守の月額で継続性は作れるが、初期は受託比率が高く粗利は低め | https://venturebeat.com/ai/you-can-now-fine-tune-your-enterprises-own-version-of-openais-o4-mini-reasoning-model-with-reinforcement-learning 、https://predibase.com/pricing |
| 主なリスクと打ち手 | △ | (1) 手法が大手基盤に取り込まれる → 手法でなく日本語の業務データ整備・評価・閉じた環境での運用を価値の中心にする。(2) 実業務で効かない → 公開ベンチの再現と日本語データでの検証を最初の関門にし、効かなければ撤退。(3) 小型モデルの上積みが小さい（Qwen 0.6B で +1.5〜2pt）→ 8B 級を主に、0.6B は端末用途に限る | https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/ |

- × はなし。△ が多く、条件付きの go。最初の関門は「GARL を再現し、日本語の業務に近いデータで、根拠を合成して SFT する方法や GRPO より良いか」を確かめること。
