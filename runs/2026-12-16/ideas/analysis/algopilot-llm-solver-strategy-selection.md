# AlgoPilot（LLMが解き方を選んでからソルバーで解く）の事業化検討

- id: algopilot-llm-solver-strategy-selection
- 判定: **no-go**（scale: small）
- 調査日: 2026-12-16

## 1. 研究の中身

- 発表: MIT News 2026-12-10。著者は Yilun Hao（筆頭）、Chuchu Fan（責任著者）ほか MIT・Harvard・MIT-IBM Computing Research Lab。発表先は NeurIPS。出典: https://news.mit.edu/2026/reasoning-system-guides-llms-choose-best-problem-solving-strategy-1210
- 論文: arXiv 2611.04079（2026-11-04 投稿）。出典: https://arxiv.org/abs/2611.04079
- 新しい点: 3つのモデルで役割を分ける。
  - SteerLLM: 5つの解き方（自然言語で考える、コードを書く、3種類の工学ソルバー）から1つを選び、手引きが要るかを決める（SFT と強化学習で学習）
  - GuideLLM: 選んだ解き方に合わせて、定式化の手引きを書く
  - ExecuteLLM: 定式化し、ソルバーを動かす
  - SteerLLM と GuideLLM は小さなファインチューニング済みモデル。土台は Qwen3-8B（arXiv アブストラクト）。
- 有用性の数値:
  - 13のベンチマーク（66分野）で、平均正答率が 38.4% から 72.9% に上がった（arXiv）。MIT News では「約38%→72%」。
  - 大きなLLMにプロンプトを工夫させた最強の比較対象（GLM-5）より 11.7 ポイント高い（arXiv）。
  - 言い換えた問題や未知の分野でも比較対象を上回ったとあるが、具体的な数値は MIT News には載っていない。
  - Selector と Guidance は、別の実行モデルに付け替えても効くと報告されている（arXiv）。
- 著者が述べている限界（MIT News）: 単純な問題では手引きがかえってコストを増やしたり、推論を乱したりすることがある。GuideLLM の学習データは人が見て整理する必要があった。今後の課題は、複数回のやり取りで解くことと、視覚情報を使った推論。
- 用途の例（MIT News）: ロボットの作業計画、サプライチェーン最適化、工場ロボットの作業順序、複数拠点への配送の調整。
- ライセンス・利用条件:
  - コードの公開は確認できなかった。arXiv にもリポジトリの記載はなく、あるのはプロジェクトページ https://sites.google.com/view/algopilot だけ。
  - 論文のライセンス表記も arXiv の抄録ページでは確認できなかった。
  - 土台の Qwen3 は商用利用できるライセンスとして知られているが、今回は一次情報で確かめていない。
  - 特許出願の有無は確認できなかった。
- 注意: 72.9% は、ベンチマーク問題のおよそ4分の1をまだ解き違えるということでもある（arXiv の数値から読める）。現場の計画にそのまま使える精度ではない。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 2025年 150億ドル → 2033年 562億ドル（2026〜2033年 年平均 +16.4%） | 世界の処方的分析（prescriptive analytics）。ソフトとサービスの合計。用途はサプライチェーン、リスク、オペレーション、収益管理など | https://www.grandviewresearch.com/industry-analysis/prescriptive-analytics-market-report |
| 2021年 49億ドル → 2026年 143億ドル（年平均 +24.0%） | 世界の処方的分析（ソフト＋サービス。導入形態・企業規模・業種別） | https://www.marketsandmarkets.com/PressReleases/prescriptive-analytics.asp |

- 2社の数字は大きく違う。2026年の値で見ると Grand View は 194億ドル、MarketsandMarkets は 143億ドル。定義と基準年が違うので、規模感の参考にとどめる。
- 日本で数理最適化・スケジューラに限った市場統計は、今回見つけられなかった。
- 需要側の背景: 2025年版中小企業白書は「人手不足は依然として深刻」とし、中小企業・小規模事業者が雇用の約7割を占めるとしている（https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/gaiyo.html）。人手不足を数値で示すデータは、今回開いたページにはなかった。
- SAM（言葉で絞り込む）: 処方的分析の大半は大企業向けのソフトとコンサルティングが占める。この研究がそのまま取れそうなのは、次の条件をすべて満たす層に限られる。
  - 計画業務（シフト・生産・配送）を Excel や担当者の経験で回している日本の中小製造・物流事業者
  - 業種専用のスケジューラも数理最適化の技術者も持っていない
  - そのうえで、業種専用 SaaS の自動作成機能では表せない独自の制約を抱えている
  
  シフトは介護・飲食向けの SaaS、生産は Asprova などの専用スケジューラ、配送はルート最適化 SaaS が既に押さえている。残る SAM は狭い。

## 3. 競合と実装例

| 企業・製品 | 内容 | AlgoPilot を使うと何が違うか |
|---|---|---|
| Gurobi Intelligence Hub（Modeler、Gurobot、Explainer、ローカル MCP サーバー） | 業務課題から本番向けモデルまでを AI が段階的に案内する。解の理由の説明や、解なしの原因診断も行う。Gurobi Portal の無料アカウントで使える。https://www.gurobi.com/solutions/innovation-lab/gail/intelligence-hub | Gurobi は MILP 前提で、AlgoPilot はソルバーを使うかどうかから選ぶ。ただし利用者が開発者なら、無料で手厚い Gurobi に勝つ理由は薄い |
| JijZept AI（株式会社Jij、β版、招待制、2025-12-25 発表） | ブラウザの対話形式で、シフト・生産・在庫・配送計画の定式化と求解、結果の可視化までを支援する。日本語で使える。https://atmarkit.itmedia.co.jp/ait/articles/2601/16/news045.html | 日本で同じ層（DX担当・エンジニア）を既に狙っている。違いは解き方の自動選択だけで、利用者から見える価値の差は小さい |
| OptiMagic（日鉄ソリューションズ中部、2026-04-06 発表） | 数理最適化と生成AIによる業務支援。専用AIがモデル構築・アルゴリズム選定・コード生成を手伝い、エンジニアが伴走する。「あらゆる業種・規模」の企業が対象。https://zaikei.co.jp/releases/3380681/ | 「中小にも数理最適化を、生成AI＋伴走で」という同じ打ち出しを、SIer の営業網で先に始めている |
| Timefold（ベルギー、2026-06 に Series A で 1,300万ドル） | 配送ルートとシフト作成の API。LLM だけでは現場の制約を守れないという問題意識で、決定的なアルゴリズムを使う。https://tech.eu/2026/06/23/timefold-raises-13m-series-a-to-scale-scheduling-optimisation-infrastructure/ | 精度と制約の厳守では Timefold が上。AlgoPilot は入力の柔軟さが強みだが、正答率 72.9% では置き換えにならない |
| らくしふオートメーション（クロスビット／SmartHR 傘下） | 介護・医療向けに AI がシフトを自動作成する。夜勤回数、連勤、資格、スタッフ同士の相性まで考慮し、月の途中の欠員にも調整案を出す（2026-09）。https://cloud.watch.impress.co.jp/docs/news/2139402.html | 業種ごとの制約が最初から入っている。汎用の自然言語入力より、導入の手間が少ない |
| Asprova（生産スケジューラ） | 国内トップシェアをうたい、世界で 3,000 本以上の導入実績がある。https://mono.ipros.com/product/detail/254501012 | 生産計画の本命。中小の一部には高価だが、AlgoPilot を足しても代わりにはならない |
| Microsoft OptiGuide（MIT ライセンスの OSS。what-if 分析、OptiMind ほか） | LLM とサプライチェーン最適化を組み合わせる。README は、内容をモデルの学習に使うことを禁じている。https://github.com/microsoft/OptiGuide | 自然言語で最適化を使う仕組みは、無料の OSS としても既にある |

- まとめ: 自然言語で最適化を使う領域には、大手ソルバー（無料の補助機能）、日本のスタートアップ・SIer、業種専用 SaaS が既にいる。AlgoPilot の新しさは「解き方を選ぶ段階を学習で行う」点で、研究としては意味がある。しかし利用者から見ると「入力すると計画が出る」体験は同じで、正答率もまだ業務水準ではない。顧客が払う理由になる差別化は、出典をもとに言うことができなかった。

## 4. ビジネスモデル（参考例）

1. 開発者向け API の従量課金・サブスクリプション（例: Timefold。ソフトに組み込まれる API として提供。価格は公開情報で確認できず。https://tech.eu/2026/06/23/timefold-raises-13m-series-a-to-scale-scheduling-optimisation-infrastructure/）
   - 払う人: SaaS ベンダーの開発チーム
   - 粗利: 計算コストが小さく高いが、精度と制約の厳守が絶対条件になる
   - 立ち上げ: OSS かフリー枠で開発者を集め、有料 API へ移す
2. 受託・伴走からプロダクト化（例: OptiMagic。テンプレート＋AI＋エンジニアの伴走。https://zaikei.co.jp/releases/3380681/）
   - 払う人: 事業会社の DX 部門（案件ごとの費用＋保守）
   - 粗利: 人手がかかるので中程度
   - 立ち上げ: 少数の案件で型を作り、ツールにまとめる
3. 業種専用 SaaS の月額（例: らくしふオートメーション。https://cloud.watch.impress.co.jp/docs/news/2139402.html）
   - 払う人: 介護・飲食の施設管理者
   - 粗利: SaaS として高いが、営業と導入支援の費用が重い
- 無料の補助機能（Gurobi Intelligence Hub）が、ソルバー本体を売るための入口として配られている点は不利。補助機能だけで課金するのは難しい。

## 5. 提供の形（案）

1. Web アプリ: 中小工場の生産管理担当が、翌週の段取りを日本語で入力すると、計画案（ガントチャート）と、守れなかった制約の一覧が返る。
2. 既存システムへのプラグイン: kintone や Excel のアドイン。シフト・配送の表をそのまま渡して最適化する。
3. SIer 向けの社内ツール・API: 定式化の下書きを AlgoPilot 型のルーターで作り、技術者が確かめてから納品する（受託の効率化）。

## 6. 技術スタック

- モデル: Qwen3-8B 程度のオープンウェイト LLM。Selector と Guidance は SFT・強化学習で自前学習が必要（論文コードは未公開）
- ソルバー: OR-Tools（CP-SAT）、HiGHS、Gurobi などの商用 MILP ソルバー、PDDL 系プランナー
- 学習: Hugging Face TRL など。学習データは、最適化ベンチマークと業務ごとの定式化例
- 実行環境: GPU 推論（vLLM 等）、生成コードを動かすサンドボックス、クラウドは AWS / GCP
- 検証層: 解が制約を満たすかの自動チェック、解なしの原因説明
- フロント: Web（ガントチャート表示）、Excel / kintone 連携

## 7. 規模の分類

- **small**: 8B モデルのファインチューニングと OSS ソルバーで作れるので、数人・数千万円規模で MVP は作れる。工場や専用チップ、規制対応は要らない。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 人手不足は深刻で、計画業務の省力化への需要はある。ただし中小がどれだけお金を払うかは確認できなかった | https://www.chusho.meti.go.jp/pamflet/hakusyo/2025/chusho/gaiyo.html |
| 市場規模と成長 | △ | 世界の処方的分析は年 16〜24% で伸びている。ただし大半は大企業向けで、日本の中小に限った規模は不明 | https://www.grandviewresearch.com/industry-analysis/prescriptive-analytics-market-report / https://www.marketsandmarkets.com/PressReleases/prescriptive-analytics.asp |
| 競合と差別化 | × | Gurobi（無料）、JijZept AI、OptiMagic、OSS の OptiGuide が同じ「自然言語で最適化」を提供している。業種専用 SaaS も自動作成を備える。解き方の自動選択は、顧客から見える差になりにくい | https://www.gurobi.com/solutions/innovation-lab/gail/intelligence-hub / https://atmarkit.itmedia.co.jp/ait/articles/2601/16/news045.html / https://zaikei.co.jp/releases/3380681/ |
| 技術の成熟度（TRL） | △ | TRL 3〜4 の目安（ベンチマークでの実証まで）。正答率 72.9% は業務に使う水準に届かず、コードも未公開 | https://arxiv.org/abs/2611.04079 |
| 必要な資金と期間 | ○ | 8B モデルの学習と OSS ソルバーで済み、MVP までは数か月・数千万円規模の見込み（推定） | |
| 規制・法務 | ○ | 計画の最適化そのものに業法の規制は見当たらない。シフトデータは従業員の個人情報なので、個人情報保護法に沿った扱いが要る | |
| 知財とライセンス | △ | 論文コードは未公開でライセンスも不明、特許も不明なので、手法は再実装が前提。OptiGuide は MIT ライセンスだが、内容を学習に使うことを禁じている | https://arxiv.org/abs/2611.04079 / https://github.com/microsoft/OptiGuide |
| 販売チャネル | △ | 中小の計画業務には、業種 SaaS と SIer が既に入り込んでいる。汎用ツールが直接売り込む経路は弱い | https://zaikei.co.jp/releases/3380681/ / https://cloud.watch.impress.co.jp/docs/news/2139402.html |
| 収益性（単価・継続性） | △ | 大手が補助機能を無料で配っているので、単価が上がりにくい。継続課金には業種ごとの作り込みが要る | https://www.gurobi.com/solutions/innovation-lab/gail/intelligence-hub |
| 主なリスクと打ち手 | △ | 誤った計画を出すリスクには、制約チェックと人による確認を必須にして対処する。競合が先に機能を足すリスクには、業種を1つに絞って対処する。ただし業種を絞ると、AlgoPilot の強み（分野をまたぐ汎用性）が消える | https://news.mit.edu/2026/reasoning-system-guides-llms-choose-best-problem-solving-strategy-1210 |

### 結論

**no-go**。「競合と差別化」が × のため。自然言語から最適化までの流れは、Gurobi（無料）、Jij、日鉄ソリューションズ中部、OSS の OptiGuide が既に提供している。AlgoPilot の新しさ（解き方の自動選択）は顧客が払う理由になりにくく、正答率 72.9%・コード未公開という点でも、業務に使う水準には届いていない。

再検討の条件: 次のいずれかが確認できた場合。
- 商用利用できるライセンスでコードと学習済みモデルが公開され、実業務データで正答率が大きく上がった
- 既存ツールでは扱えない「最適化と非最適化が混ざった業務」（例: 現場の段取り計画と文書作業の組み合わせ）に、強い需要があると示された

## 確かめられなかったこと

- 論文コード・モデルの公開予定と、ライセンス・特許
- 日本の中小向け数理最適化・スケジューラ市場の統計値
- Gurobi Intelligence Hub の有料プラン、JijZept AI・OptiMagic・Timefold の価格
- 言い換えた問題・未知の分野での具体的な数値
