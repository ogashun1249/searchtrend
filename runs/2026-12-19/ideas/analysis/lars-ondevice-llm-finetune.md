# LARS（端末上の LLM 微調整で活性化メモリを減らす手法）事業化検討

- id: lars-ondevice-llm-finetune
- 判定: **no-go**（規模の分類: small）
- 調査日: 2026-12-18

## 1. 研究の中身

- 発表元: MIT CSAIL と Harvard ほか（Irene Tenison、Stella Ahn、Miriam Kim、Ebtisam Alshehri、Lalana Kagal）。MIT News 2026-12-17 掲載（https://news.mit.edu/2026/to-adapt-ai-model-to-small-device-keep-training-notes-concise-1217）。
- 論文: "Activation-Efficient Fine-Tuning via Sequence-Compressed Low-Rank Subspaces"。arXiv 初版は 2026-04-06、v2 は 2026-10-19（https://arxiv.org/abs/2604.22783）。AACL 2026 の long paper（https://aclanthology.org/2026.aacl-long.255/）。研究自体は新しくない。MIT News の記事が 12 月に出たため目に付いた。
- 何が新しいか: LoRA などの PEFT は更新するパラメータを減らすが、学習中に保存する中間の活性値（activation）は減らない。LARS はアダプタが保存する活性値を系列方向に圧縮した低ランク部分空間にまとめる。保存量は O(BSRL) から O(BRL) になり、系列長 S に依存しなくなる（arXiv 要旨）。量子化など他のメモリ削減手法とも併用できるとされる（MIT News）。
- 数値（論文要旨。https://arxiv.org/abs/2604.22783）:
  - 系列長 S=1024 で、LoRA よりメモリ使用量が GPU で 23%、CPU で 47.8% 少ない。
  - CPU での 1 ステップあたり平均電力は 22.43% 減、エネルギーは 22.06% 減。
- 数値（MIT News）:
  - Raspberry Pi 5（8GB）で、128,000 トークンの文脈では LoRA より 9% 少ないメモリで済んだ。文脈が長いほど差は広がる。
  - NVIDIA GPU では最良のベースラインより約 10GB 少なく、AMD CPU では約 2 倍の削減量。
  - 精度: 詳細な質問では LoRA よりわずかに低い。
- 比較対象は LoRA と IA3（https://huggingface.co/papers/2604.22783）。使ったモデル名と規模は要旨と HF のページからは分からなかった。
- コードとライセンス: arXiv、HF Papers、MIT News のどこにもリポジトリへのリンクやライセンスの記載がない。コードが公開されているか、商用で使えるかは**確認できなかった**。特許出願の有無も分からない（MIT の技術ライセンス窓口は未確認）。ただし手法は論文で公開されているので、第三者が作り直すことはできる。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 2025年 107億ドル → 2033年 755億ドル（2026〜2033年の CAGR 27.8%） | 世界のオンデバイス AI。ハードとソフトの合計で、スマホ・ウェアラブル・車載なども含む | https://www.grandviewresearch.com/industry-analysis/on-device-ai-market-report |
| 2025年 25億ドル → 2033年 197億ドル（CAGR 29.9%） | 世界のエッジ AI ソフトウェア（ソリューションとサービス） | https://www.grandviewresearch.com/industry-analysis/edge-ai-software-market-report |
| 2024年 1兆3,412億円 → 2029年 4兆1,873億円（CAGR 25.6%） | 国内の AI システム市場（支出額ベース。生成 AI、予測・認識系 AI、AI エージェントを含む） | https://www.idc.com/resource-center/press-releases/%E5%9B%BD%E5%86%85ai%E3%82%B7%E3%82%B9%E3%83%86%E3%83%A0%E5%B8%82%E5%A0%B4%E4%BA%88%E6%B8%AC%E3%82%92%E7%99%BA%E8%A1%A8/ |

- 上の 3 つは範囲が違うので、足したり比べたりできない。Technavio、MarketsandMarkets、BCC Research も同じ分野のレポートを出しているが、数字は確かめていない。
- SAM の絞り込み（言葉で）: 研究がそのまま効くのは「LLM の推論」ではなく「**メモリの少ない端末（CPU、8〜16GB 程度の PC・小型機・スマホ）で、長い文脈のデータを使って LLM を微調整する**」場面に限られる。たとえば機密データを社外に出せない医療・士業・工場・防衛向けの、ローカルでの微調整ツールとその導入支援。上のオンデバイス AI 市場の大部分は推論とハードウェアで、端末上での「学習」ツールに当たる部分を切り出した統計は見つからなかった。SAM は小さく、数字にもできない。

## 3. 競合と実装例

| 企業・製品 | 提供形態・価格・資金 | この研究を使うと何が違うか |
|---|---|---|
| Unsloth（YC S24、12人） | OSS（コア部分は Apache 2.0、Studio UI は AGPL-3.0）。無料。「30倍速く、メモリは90%少ない」と主張。GitHub スターは4万（https://www.ycombinator.com/companies/unsloth-ai, https://resources.rework.com/tools/ai-data-infra/best-llm-fine-tuning-platforms-2026） | LARS は活性化メモリの削減で、Unsloth の独自カーネルや勾配チェックポイントと**組み合わせられる部品**にとどまる。Unsloth 側が論文を実装すれば差はなくなる |
| Tether QVAC Fabric LLM | 2025-12 発表。Apache 2.0 の OSS。Adreno や Mali などのモバイル GPU、iOS/Android/PC での LoRA 微調整に対応（https://tether.io/news/tether-data-introduces-qvac-fabric-llm-the-edge-first-llm-inference-runtime-and-generalized-llm-lora-fine-tuning-framework-for-modern-ai-models-on-heterogeneous-gpus-smartphones-laptops-and-server/, https://huggingface.co/blog/qvac/fabric-llm-finetune） | 「端末上で LoRA 微調整」は無料の OSS で既にできる。LARS で足せるのは CPU や長文脈でのメモリと電力の削減（LoRA 比で CPU 47.8% 減）だけ |
| Together AI / Fireworks AI（クラウドの微調整） | Together は 100万学習トークンあたり 0.34ドル（Llama 3.1 8B の LoRA）から。Fireworks の専用学習は 8ドル/GPU 時間から（https://resources.rework.com/tools/ai-data-infra/best-llm-fine-tuning-platforms-2026, https://together.ai/fine-tuning） | クラウドに出せないデータを扱える点は違う。ただし、それは LARS ではなく「ローカルで学習する」こと自体の差 |
| Predibase | 微調整の基盤。Series A で 2,800万ドルを調達（https://trysignalbase.com/news/funding/predibase-secures-28m-in-series-a-funding-to-revolutionize-reinforcement-fine-tuning-for-ai-teams） | 同上 |
| EdgeRunner AI | シードで 550万ドル（2024-07）。ネットにつながない端末で動く、用途特化の小型モデル。企業・政府向け（https://vmblog.com/bylines/edgerunner-ai-emerges-from-stealth-with-5-5m-seed-funding-to-build-generative-ai-for-the-edge/） | 同じ「機密・オフライン」の需要を既に狙っている。LARS は内部の効率化にとどまる |
| Apple Foundation Models adapter training | Apple の端末内モデル用に LoRA アダプタを学習するツールキット（https://developer.apple.com/apple-intelligence/foundation-models-adapter） | OS ベンダーが自分の基盤でアダプタ学習を提供しており、端末内の個人化は OS 側に取り込まれやすい |
| 学術上の近い手法 | CompAct（https://arxiv.org/html/2410.15352v2）、低ランク活性化圧縮（https://arxiv.org/abs/2509.23472v1）、LoRA-FA（https://arxiv.org/pdf/2308.03303）、CARE-LoRA（https://arxiv.org/pdf/2607.11940） | 活性化を圧縮する発想は他にもある。LARS の固有の点は系列方向に圧縮することで、長文脈で効く |

**差別化の評価**: LARS の効果ははっきりしている（CPU で LoRA 比 47.8% のメモリ削減、電力 22% 減）。しかし、(a) 無料 OSS（Unsloth、QVAC Fabric）に後から組み込める単なる機能で、(b) コードも商用ライセンスも未確認で、(c) 精度はわずかに下がる。この手法を核にした独立した製品で、顧客が「乗り換えてお金を払う理由」は言えない。差別化は × と判定する。

## 4. ビジネスモデル（参考例）

1. **オープンソース＋商用サポート・有償 UI**（例: Unsloth。コアは Apache 2.0、Studio は AGPL-3.0。https://resources.rework.com/tools/ai-data-infra/best-llm-fine-tuning-platforms-2026）。払うのは企業の ML チームで、サポート・企業向け機能・マルチ GPU 対応に払う。粗利は高い（ソフトウェア）が、まず無料で利用者を集める必要があり、時間がかかる。
2. **学習トークンの従量課金**（例: Together AI。100万トークンあたり 0.34ドルから。https://together.ai/fine-tuning）。クラウドの GPU 原価に上乗せするモデル。端末上での学習とは相容れない。
3. **受託（オンプレの導入支援）→ プロダクト化**（例: EdgeRunner AI のような企業・政府向けのオフライン LLM。https://vmblog.com/bylines/edgerunner-ai-emerges-from-stealth-with-5-5m-seed-funding-to-build-generative-ai-for-the-edge/）。中小の医療・士業・工場が導入支援と保守に払う。粗利は人件費しだい。立ち上げは、受託で事例を作る → 手順をツールにまとめる → 月額保守、の順。ただしこのモデルで価値を生むのは「ローカルの LLM 導入」そのもので、LARS の寄与は小さい。

## 5. 提供の形（案）

1. ローカル微調整ツール（デスクトップアプリ／CLI）: 中小の法律事務所や医療機関の IT 担当が、手元の 16GB 程度の PC で、自社文書を使って小型 LLM を夜間に微調整する。
2. 既存の OSS 基盤へのプラグイン（PEFT や Unsloth 向けのアダプタ実装）: ML エンジニアが長文脈の微調整で GPU メモリが足りないときに切り替えて使う。収益化は難しい。
3. 組み込み・産業端末向け SDK: 工場の検査端末やオフラインの現場端末で、現場の記録を使って再学習する。端末の CPU が非力なほど LARS が効く。

## 6. 技術スタック

- モデル: Llama 3、Qwen3、Gemma 3 などのオープンウェイトの小型 LLM（1〜8B）
- 学習: PyTorch、Hugging Face PEFT（LoRA）、LARS の実装（自前で作り直す必要がある可能性が高い）、量子化（bitsandbytes や GGUF への変換）
- 端末側の実行: llama.cpp、QVAC Fabric、Apple MLX / Core ML、ONNX Runtime
- デバイス: x86/ARM の CPU を積んだ PC、Raspberry Pi 5 級の小型機、Apple Silicon、Snapdragon 搭載スマホ
- データ: 顧客の社内文書（暗号化した保存と、端末内で完結する前処理）

## 7. 規模の分類

**small**。オープンウェイトのモデルと OSS の学習基盤の上にソフトウェアを載せるだけで、数人・数百万〜数千万円で MVP を作れる。専用チップや大規模なデータは要らない。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 機密データでのローカル LLM 需要はある。ただし多くの用途は RAG と推論で足り、「端末で学習まで」する必然性は限られる。強い需要が出典で確かめられたのは防衛・政府などの一部 | https://vmblog.com/bylines/edgerunner-ai-emerges-from-stealth-with-5-5m-seed-funding-to-build-generative-ai-for-the-edge/ |
| 市場規模と成長 | △ | 隣接するオンデバイス AI は CAGR 27.8%、エッジ AI ソフトは 29.9% で成長している。ただし端末上での学習ツールの SAM は数字にできない | https://www.grandviewresearch.com/industry-analysis/on-device-ai-market-report |
| 競合と差別化 | × | 無料 OSS（Unsloth、QVAC Fabric）が既に端末・ローカルでの微調整を提供している。LARS は後から組み込める機能にとどまり、独立した製品として差別化できない | https://www.ycombinator.com/companies/unsloth-ai |
| 技術の成熟度（TRL） | △ | TRL 3〜4 の目安（論文での実証、Raspberry Pi 5・GPU・CPU での実験）。精度はわずかに下がる。製品で使える実装はない | https://arxiv.org/abs/2604.22783 |
| 必要な資金と期間 | ○ | ソフトウェアのみで、小資本・半年程度で MVP を作れる見込み（推定。出典なし） | |
| 規制・法務 | ○ | データが端末から出ないので、個人情報保護の面ではむしろ有利。医療で診断に使う場合は別途プログラム医療機器の規制がかかる | |
| 知財とライセンス | △ | コード公開もライセンスも未確認。特許出願の有無も分からない。論文から作り直すなら使えるが、権利の確認が要る | https://huggingface.co/papers/2604.22783 |
| 販売チャネル | △ | 開発者向けは OSS コミュニティ経由で広がるが、無料が前提。中小企業向けは SIer 経由になり、営業のコストが重い | |
| 収益性（単価・継続性） | △ | 競合がほぼ無料（Unsloth、QVAC）で単価を取りにくい。受託型なら単価は取れるが、価値の源泉は LARS ではない | https://resources.rework.com/tools/ai-data-infra/best-llm-fine-tuning-platforms-2026 |
| 主なリスクと打ち手 | △ | リスク: OSS や OS ベンダー（Apple のアダプタ学習）に機能ごと取り込まれる。打ち手: LARS を OSS に寄稿して名前を売り、受託を取る程度 | https://developer.apple.com/apple-intelligence/foundation-models-adapter |

**結論**: × が 1 つ（競合と差別化）あるので no-go とする。LARS は良い研究だが、事業としては「既存の微調整 OSS に入る一機能」にとどまる。単独では参入の余地が確かめられなかった。代わりに、試してみた記事（/articles）の題材として、Raspberry Pi や CPU で LoRA と比べてメモリを測る検証のほうが向いている（コードが公開された場合）。

## 確かめられなかったこと
- LARS のコード公開の有無、ライセンス、特許出願
- 実験に使ったモデル名と規模
- 端末上の学習ツールに当たる市場を切り出した数字
- Unsloth の資金調達額（YC のページに記載なし）
