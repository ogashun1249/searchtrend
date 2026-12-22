# LLM の応答を証明する監査サービス（FlashProve）

- 判定: **no-go** / 規模: **small**
- 理由: 技術の前進は大きいが、公式に「研究用の試作」とされ、独立したセキュリティ監査がない。証明を作るのは推論事業者で、第三者だけでは始められない。モデルの同一性を確かめたい需要の兆しはあるものの、ハードウェア方式（TEE など）が先に商用化しており、それでは足りず暗号証明にお金を払う顧客を出典で示せなかったため、no-go とする。
- 調査日: 2026-12-22

## 1. 研究の中身

FlashProve は、LLM の応答が、事業者が事前にコミット（内容を固定して公開）したモデルと整合することを、重みを見せずに証明する Anthropic の試作。初版は2026年11月、更新版は2026-12-17に公開された。

更新版で新しくなった点（出典: https://www.anthropic.com/research/progress-on-flashprove）
- モデルの構造も隠せる。Llama 4 Maverick と Nemotron 3 Super のどちらかを明かさない実証がある。
- 決めた安全対策が、その依頼と応答に対して実行されたことを証明できる。
- 証明の速度は、1kトークンの依頼で H100 1枚あたり110から最大3,680トークン/秒になった。構造を隠すと2,900。
- 検証は CPU 1コアで0.3〜0.6秒（1kトークン）。

費用と限界（出典: 同じページ）
- 「3〜5倍」は vLLM の prefill（入力の処理）と比べた値。実際に近い負荷では、チャットで vLLM の提供時間の6〜16倍、長いエージェント処理で160〜190倍かかる。
- 128kトークンでは430トークン/秒まで落ち、prefill の18〜24倍になる。証明の大きさは1kで23MB、128kで47MB。
- 保証するのは「コミットしたモデルに十分近い」ことで、トークンの完全一致ではない。4ビット版の応答が、10ビット版の検査をおおむね通った例もある。**量子化によるすり替えを必ず見つける道具ではない**。
- 独立したセキュリティ監査はない。Lean の証明は健全性などを扱うが、GPU の証明器はテストだけ。
- 証明は「何が実行されなかったか」を示さない。

ライセンス: 初版のコード、Lean の証明、文書は Apache 2.0（https://www.anthropic.com/research/provable-inference）。Llama 4 の重みは含まれず、Meta のライセンスに従う（同）。README は「保守せず、外部からの変更も受け付けない研究成果物」としている（https://github.com/anthropics/FlashProve、2026-11-03時点の写し）。更新版のページにライセンス名はなく、更新後のリポジトリは確認できていない。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 2026年 4.92億ドル → 2030年 10億ドル超 | AIガバナンス基盤への支出（Gartner） | https://gartner.com/en/newsroom/press-releases/2026-02-17-gartner-global-ai-regulations-fuel-billion-dollar-market-for-ai-governance-platforms |
| 2033年 35.902億ドル | AIガバナンス市場（Grand View Research。表題のみ確認） | https://www.grandviewresearch.com/press-release/global-ai-governance-market |

2つは範囲も年も違い、そのまま比べられない。どちらも推論の証明だけの市場ではなく、その規模の統計は見つからなかった。

取れる可能性がある市場（SAM）は、次の3条件がそろう所に限られる。
1. モデルの重みや構造を公開できない事業者がいる。
2. 買い手や監査人が、その事業者もハードウェアの製造元も信用したくない。
3. 重い計算費を払ってでも、応答ごと、または抜き取りの証拠が要る。

Anthropic は用途として、規制当局による確認、改ざんの検知、文章の来歴、承認済みモデルの強制を挙げるが、採用者の名前はない（https://www.anthropic.com/research/provable-inference）。

## 3. 競合と実装例

| 名前 | 状況 | FlashProve を使うと違う点 |
|---|---|---|
| Tinfoil | TEE の中で推論する商用 API。重みの指紋を実行環境に結び付ける。DuckDuckGo などが顧客（https://tinfoil.sh/llms.txt） | ハードウェア製造元への信頼が要らない。計算はずっと重い |
| Lucid Computing | 配備モデルが評価時と同じかなどを検証。2026-11-04に約1,300万ドルを調達、最初の商用契約があるとされる（https://dealroom.co/news/169774-lucid-computing-raises-13m-seed-for-verifiable-ai-infrastructure/） | ソフトウェアだけで証明できる |
| Lagrange DeepProve | GPT-2 と Gemma3 の推論を証明。防衛の試作に統合（https://www.lagrange.dev/blog/lagranges-year-in-review-2025）。会社は2024年に1,320万ドルを調達（https://www.theblock.co/post/293176/peter-thiel-founders-fund-seed-round-lagrange-labs） | Anthropic の比較では DeepProve は Gemma 3 で約1.4トークン/秒（https://www.anthropic.com/research/provable-inference）。モデルも機材も違うため、単純な倍率にはできない |
| Inference Labs | 630万ドルを調達（https://www.theblock.co/post/360011/inference-labs-raises-6-3m-to-secure-ai-agents-through-verifiable-inference-protocol） | 大型 LLM での実証がある |
| Kimi Vendor Verifier | 事業者ごとの品質のずれを測る OSS（https://www.kimi.com/en/blog/kimi-vendor-verifier） | 応答1件ごとに確かめられる。ただし事業者の協力が要る |
| さくらインターネット・Acompany | 国内の H200 で秘匿推論とリモートアテステーションを検証（2026-06-23発表、https://prtimes.jp/main/html/rd/p/000000133.000046917.html） | 同じくハードウェアへの信頼を減らせる |

参入の余地を検討した結果
- **課題はある。** ソフトウェアだけの監査では、モデルのすり替えを確実には見つけられない（https://arxiv.org/abs/2504.04715v2）。Lucid Computing の商用契約も需要の兆しといえる。
- **ただし先に選ばれそうな解がある。** 上の論文が勧めるのは TEE で、H100 の TEE による処理量の低下は4〜8%（https://arxiv.org/abs/2509.18886）。
- **日本での余地も示せない。** 金融庁の文書は、基盤モデルが外部事業者によって頻繁に更新されることや、外部事業者の管理を課題に挙げる（https://www.fsa.go.jp/news/r7/sonota/20260303/aidp_version1.1.pdf、p.30〜31）。しかし推論の証明やすり替えには触れておらず、台帳や契約による管理で足りないとは読めない。

「TEE では足りず、暗号証明を買うのは誰か」に出典つきで答えられないため × とした。既存の製品や OSS があること自体は理由にしていない。

## 4. ビジネスモデル

- **推論 API の従量課金に検証を含める**: Tinfoil はトークン課金で、企業向けは個別見積もり（https://tinfoil.sh/llms.txt）。払うのは API の利用企業。
- **検証基盤の契約**: Lucid Computing の形（https://dealroom.co/news/169774-lucid-computing-raises-13m-seed-for-verifiable-ai-infrastructure/）。払うのは評価機関やソブリン AI の運営者と考えられるが、価格は公開されていない。

粗利は証明の GPU 費に左右されるため、全件ではなく抜き取りの証明が前提になる。立ち上げるなら、検証と記録のソフト、推論事業者1社との実証、監査側への有償提供の順。証明に払われた単価の実例は見つからず、採算は計算できない。

## 5. 提供の形

1. **推論事業者向けの証明器と、買い手向けの検証 SDK**: 契約先の監査担当が、抜き取った応答を手元の CPU で検証する。
2. **コミットメントの登録簿**: 評価機関が「評価したモデル」の ID を登録し、利用者が本番の応答と照合する。ID は検査対象のサーバーではなく信頼できる相手から得る必要があり（https://github.com/anthropics/FlashProve）、中立の第三者が役立つ。最も有望だが、支払い手は未確認。
3. **LLM ゲートウェイのプラグイン**: 検証結果を監査ログに残す。

## 6. 技術スタック

- FlashProve（証明器は CUDA、検証器は CPU。新版に Rust の検証器）
- NVIDIA H100（新しい証明器の測定は8枚構成）
- vLLM などの推論サーバー
- Lean 4 の形式証明、Aeneas
- 証明を置くオブジェクトストレージ、コミットメントの公開台帳、検証 API
- TEE（Intel TDX、NVIDIA Confidential Computing）との併用

初版の証明器は H100 80GB、Maverick の実行には330GBのメモリと245GBのディスクを求める（https://github.com/anthropics/FlashProve、11月時点）。

## 7. 規模の分類

`small`。検証 SDK と登録簿は、公開コードを使って少人数で MVP を作れる見込み。ただし証明側を自社で運用すると GPU 費と暗号の監査費が加わる。金額の出典はなく、筆者の判断。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | ソフトウェアだけの監査ではモデルのすり替えを確実に見つけられないという研究があり、課題は実在する。暗号証明に支払う顧客は確認できなかった | https://arxiv.org/abs/2504.04715v2 |
| 市場規模と成長 | △ | AIガバナンス基盤は2026年4.92億ドル、2030年10億ドル超の予測。推論の証明だけの市場規模は見つからない | https://gartner.com/en/newsroom/press-releases/2026-02-17-gartner-global-ai-regulations-fuel-billion-dollar-market-for-ai-governance-platforms |
| 競合と差別化 | × | ハードウェアを信用しない点は明確に新しい。しかし TEE 方式は GPU での性能低下が4〜8%と軽く、商用品もある。TEE では足りず暗号証明を買う顧客を具体的に示せない | https://arxiv.org/abs/2509.18886 |
| 技術の成熟度（TRL） | × | TRL 4 程度と判断（筆者の目安）。研究用の試作で、独立監査なし、GPU 証明器は形式証明の対象外 | https://www.anthropic.com/research/progress-on-flashprove |
| 必要な資金と期間 | △ | 検証側だけなら少人数で作れる。証明側は H100 と暗号の監査が要る。金額と期間の出典はない | https://www.anthropic.com/research/progress-on-flashprove |
| 規制・法務 | △ | 金融庁の文書は外部事業者のリスク管理を求めるが、推論の証明には触れていない。暗号の輸出管理は該否を未確認 | https://www.fsa.go.jp/news/r7/sonota/20260303/aidp_version1.1.pdf |
| 知財とライセンス | △ | 初版は Apache 2.0。12月の更新版のライセンス表記と特許は未確認。Llama 4 の重みは Meta のライセンスに従う | https://www.anthropic.com/research/provable-inference |
| 販売チャネル | △ | 証明を作る推論事業者の協力が必須で、買い手だけに売っても動かない。採用した事業者は確認できなかった | https://www.anthropic.com/research/provable-inference |
| 収益性（単価・継続性） | △ | 追加の計算費が重く、実際に近い負荷では vLLM の6〜16倍、長いエージェント処理では160〜190倍の時間がかかる。証明の単価の実例はない | https://www.anthropic.com/research/progress-on-flashprove |
| 主なリスクと打ち手 | △ | コードは保守されず、外部からの変更も受け付けない（11月時点の README）。協力する推論事業者1社と、費用を払う監査側1社が見つかるまで着手しない | https://github.com/anthropics/FlashProve |

## 再検討の条件

- 商用の推論事業者が、FlashProve か同種の証明を採用する。
- 独立したセキュリティ監査が公開される。
- 規制、調達要件、または評価機関が、ハードウェアに頼らない推論の証拠を求める。

## 確かめられなかったこと

- 更新版リポジトリの現在のライセンスと保守方針（GitHub に直接アクセスできず、11月の写しだけ確認）
- 関連する特許の有無、暗号の輸出管理での扱い
- 暗号証明に支払っている顧客と、その単価
- Tinfoil の調達額

## 使った出典

- https://www.anthropic.com/research/progress-on-flashprove
- https://www.anthropic.com/research/provable-inference
- https://github.com/anthropics/FlashProve
- https://arxiv.org/abs/2504.04715v2
- https://arxiv.org/abs/2509.18886
- https://tinfoil.sh/llms.txt
- https://dealroom.co/news/169774-lucid-computing-raises-13m-seed-for-verifiable-ai-infrastructure/
- https://www.kimi.com/en/blog/kimi-vendor-verifier
- https://www.lagrange.dev/blog/lagranges-year-in-review-2025
- https://www.theblock.co/post/293176/peter-thiel-founders-fund-seed-round-lagrange-labs
- https://www.theblock.co/post/360011/inference-labs-raises-6-3m-to-secure-ai-agents-through-verifiable-inference-protocol
- https://prtimes.jp/main/html/rd/p/000000133.000046917.html
- https://www.fsa.go.jp/news/r7/sonota/20260303/aidp_version1.1.pdf
- https://gartner.com/en/newsroom/press-releases/2026-02-17-gartner-global-ai-regulations-fuel-billion-dollar-market-for-ai-governance-platforms
- https://www.grandviewresearch.com/press-release/global-ai-governance-market
