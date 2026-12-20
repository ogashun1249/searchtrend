# Magnetar（Microsoft Research）: 標準ハッシュだけで動く耐量子 RV64 zkVM の事業化検討

- id: magnetar-hash-based-zkvm
- 判定: **no-go**（規模の分類: small）
- 調査日: 2026-12-20

## 1. 研究の中身

- 一次情報: Microsoft Research ブログ（2026-10-15）https://www.microsoft.com/en-us/research/blog/proof-based-general-purpose-computing-with-magnetar/ 、論文 IACR ePrint 2026/2423（Srinath Setty 著、2026-10-09 受付、プレプリント）https://eprint.iacr.org/2026/2423
- 新しい点: RV64I にコンパイルした普通のプログラム（Rust、Go、C）の実行を証明する zkVM。論文の主張では「汎用の RV64I 証明」「ハッシュだけに基づく耐量子安全性」「効率のよい再帰」を兼ね備えた初の zkVM。楕円曲線・格子・Poseidon のような代数的ハッシュ・Reed-Solomon の近接ギャップ予想に頼らず、SHA-256 や SHA-3 などの標準ハッシュだけを使う。証明エンジンは BinarySpartan（https://eprint.iacr.org/2026/2423）。
- 数値（論文、M4 Max の 12 性能コア、120 ビットの証明可能安全性）（https://eprint.iacr.org/2026/2423）:
  - 証明速度 毎秒 650万〜770万サイクル（ブログでは毎秒 720万〜870万命令、最適化版で 950万〜1,280万）（https://www.microsoft.com/en-us/research/blog/proof-based-general-purpose-computing-with-magnetar/）
  - 証明サイズ 約 600 KiB、検証 10〜12 ms
  - 15 の作業で SP1 Hypercube の 22〜57 倍（幾何平均 約35倍）、Jolt-Dory の 10〜33 倍（約16倍）、Jolt-Akita の 5〜18 倍（約8.5倍）。証明は SP1 Hypercube より約 4.6 倍小さい。Jolt は 100 KiB 未満と小さいが、楕円曲線や格子の仮定に頼る。
- 想定用途（ブログ）: AI エージェントが割り当てられた方針どおりに動いたことの証明、規制下の金融機関が取引を公開せずに正しく処理したことの証明、データパイプライン、EVM インタプリタ（zkEVM）、台帳・ブロックチェーン。
- ライセンス・利用条件:
  - 公式の実装コードは公開されていない。ブログ・プロジェクトページ・論文のどこにもリポジトリやコードのライセンスの記載がない。論文の本文だけが CC BY（https://eprint.iacr.org/2026/2423 、https://www.microsoft.com/en-us/research/project/proof-based-general-purpose-computing/）。ブログにあるのは ZKP の用途を尋ねる問い合わせフォームだけ。
  - 先行研究の Nova は MIT ライセンスで公開されている（https://github.com/microsoft/Nova）。ただし Magnetar の中核（BinarySpartan、binary field 上の構成）がそこに含まれるかは確認できなかった。
  - 第三者が論文から作り直した実装はある。例: tangle-discovery/magnetar-rust（MIT/Apache-2.0）。2026-10-27 の自前計測で毎秒 2,552 サイクル、論文より約 3,000 倍遅い。「Do not protect anything with this」と明記し、外部の暗号学者のレビューはなく、自前の監査でトランスクリプトの不備も見つけている（https://github.com/tangle-discovery/magnetar-rust）。
  - 特許: Microsoft の出願状況は確認できなかった。

## 2. 市場

| 数字 | 範囲 | 出典 |
|---|---|---|
| 2024年 12.8億ドル → 2033年 76億ドル、CAGR 22.1%（2025〜2033）。2026年の推計は 19億ドル | ゼロ知識証明の世界市場（ソフトウェア・ハードウェア・サービス。最大の用途は BFSI、最大の地域は北米で 27.8%、最も伸びるのはアジア太平洋） | Grand View Research https://www.grandviewresearch.com/industry-analysis/zero-knowledge-proof-market-report |
| 2025年 13.2億ドル → 2026年 17.3億ドル → 2030年 51.2億ドル、CAGR 31.1%（2026〜2030） | ゼロ知識証明の世界市場（区分はほぼ同じ） | The Business Research Company https://www.thebusinessresearchcompany.com/report/zero-knowledge-proofs-market-report |

- 2社とも 2024〜2025年でおよそ 13億ドル規模とみている。伸び率は 22% と 31% で差が大きい。MarketsandMarkets のページは該当するレポートを表示しなかった（https://www.marketsandmarkets.com/Market-Reports/zero-knowledge-proof-market-226165076.html）。官公庁の統計は見つからなかった。
- SAM（言葉で絞り込む）: 上の市場は ID や暗号資産のプライバシー用途を広く含む。この研究がそのまま取れるのは「汎用プログラムの実行証明（verifiable compute / zkVM の証明生成）」で、実際の需要はブロックチェーンのロールアップに集中している。この層の価格は急速にコモディティ化している。例: RISC Zero 系の Boundless は、市場で決まる証明コストの中央値を「10億サイクルあたり 0.04 ドル未満」と公表している（2026-01-06、https://boundlessfdn.org/blog/real-economics-of-proving 、自社に有利なマーケティング資料である点に注意）。ブロックチェーン以外の企業向け用途（監査・規制報告・AI 推論の証明）は、日本では需要を数字で示す出典が見つからなかった。

## 3. 競合と実装例

| 企業 | 内容 | 資金・価格 | Magnetar を使うと何が違うか |
|---|---|---|---|
| Succinct（SP1 / SP1 Hypercube） | OSS の RISC-V zkVM と分散型の証明ネットワーク | Paradigm 主導で 5,500万ドル（https://blog.succinct.xyz/series-a/） | 論文の計測で 22〜57 倍速く、証明は 4.6 倍小さい（https://eprint.iacr.org/2026/2423）。ただし Succinct は OSS の開発体制と資金で手法を取り込める |
| RISC Zero / Boundless | RISC-V zkVM と証明マーケット | シリーズA 4,000万ドル（https://www.theblock.co/post/240414/risc-zero-secures-40-million-series-a-for-zero-knowledge-virtual-machine）、10億サイクル 0.04ドル未満（https://boundlessfdn.org/blog/real-economics-of-proving） | 標準ハッシュだけに頼り、近接ギャップ予想にも頼らない。ただし RISC Zero も FRI 系のハッシュベースで、「耐量子」だけでは差にならない |
| a16z Jolt | OSS の RISC-V zkVM | OSS（https://github.com/a16z/jolt） | Jolt-Akita の 5〜18 倍速い（https://eprint.iacr.org/2026/2423） |
| Space and Time（Proof of SQL） | 検証可能な SQL。AI エージェント向けに私有データの検証も | Microsoft M12 主導で 2,000万ドル（https://techcrunch.com/2022/09/27/microsofts-m12-led-20m-investment-in-web3-platform-space-and-time） | 汎用プログラムを証明できる。SQL に限らない |
| Inference Labs | AI 推論の検証プロトコル | 630万ドル（https://www.theblock.co/post/360011/inference-labs-raises-6-3m-to-secure-ai-agents-through-verifiable-inference-protocol） | 汎用 VM の上で方針どおりかを証明できる。ML に特化した証明より遅くなる可能性がある（未検証） |
| NTT（研究） | 汎用のゼロ知識アーギュメント。IOWN PETs で実用化を目指す（2024-09-19 発表） | 研究段階（https://businessnetwork.jp/article/22969/） | 日本の大手が自前で研究していて、国内の大企業向け案件では競合になりうる |

参入の余地の評価:
- 新しさ（速度、標準ハッシュだけ）は Microsoft の論文の成果で、こちらの資産ではない。公式コードはなく、作り直し実装は 3,000 倍遅く、レビューもされていない（https://github.com/tangle-discovery/magnetar-rust）。資金のある OSS の zkVM 各社が同じ手法を取り込めば、速度の差は消える。
- 日本市場という切り口: 政府は PQC へ原則 2035 年までに移るとし、2026 年度に工程表を作る（https://atmarkit.itmedia.co.jp/ait/articles/2512/08/news045.html）。ただし対象は主に公開鍵暗号の置き換えで、zkVM で計算を証明することへの需要ではない。デジタル庁の属性証明の会議（2026-02-26）では選択的開示が論点だが、ゼロ知識証明への言及はない（https://www.digital.go.jp/councils/vc-diw-governance/cc8bf237-9ea5-4ceb-b51c-cd10c637a815）。金融庁の FinTech 実証実験ハブの最新案件（AML の情報共有、2026-07-24 結果公表）も ZKP を使っていない（https://www.fsa.go.jp/news/r8/sonota/20260724-4/20260724.html）。
- 以上から、「日本のどの顧客が、なぜ既存の zkVM（SP1、RISC Zero、Jolt）では足りず、お金を払うのか」を出典で具体的に示せなかった。よって「競合と差別化」は ×。

## 4. ビジネスモデル（参考例）

1. 証明マーケット・従量課金: Boundless。証明を依頼するロールアップが、届いた証明の分だけ払う。10億サイクルあたり 0.04 ドル未満と単価が非常に低く、粗利は GPU 設備の稼働率で決まる（https://boundlessfdn.org/blog/real-economics-of-proving）。後から入る小さな会社には不利。
2. OSS＋ネットワーク・トークン: Succinct。SP1 を OSS で配り、証明ネットワークとトークンで収益化する（https://www.theblock.co/amp/post/365606/succinct-mainnet-prove-token）。資金調達と暗号資産の規制への対応が前提になる。
3. 受託＋プロダクト化（企業向けの検証可能な計算）: Space and Time は、検証可能な SQL を AI エージェント・企業データの検証に広げている（https://decrypt.co/382697/microsoft-backed-space-and-time-launches-platform-to-let-ai-agents-verify-private-data）。日本で同じことをするなら、監査法人・金融機関向けの PoC 受託（数百万円規模を想定、出典なし、推測）から始め、証明 SDK のサポート契約へ広げる順番になる。ただし国内に払う顧客がいることを示す出典はない。

## 5. 提供の形（案）

1. 既存のバッチ処理（規制報告の集計、ポイント・手数料の計算など）に付ける「証明付き実行」の API。計算した側が監査する側へ、証明と結果を渡す。
2. AI エージェントの行動ログを方針どおりかを証明する、エージェント基盤へのプラグイン（ブログの用途例に沿う）。
3. 日本の金融機関・SIer 向けに、オンプレミスで動く証明 SDK と運用サポート。
いずれも、公式実装の公開か、安全性レビュー済みの実装が前提になる。

## 6. 技術スタック

- 証明系: Magnetar（公式実装は未公開）。代わりに論文から作り直した Rust 実装、または SP1、RISC Zero、Jolt。
- プログラム: Rust、Go、C を RV64I にクロスコンパイル（riscv64 ツールチェーン）。
- ハッシュ: SHA-256、SHA-3（論文によれば BLAKE3 を使う作り直し実装もある）。
- 実行基盤: 多コア CPU（論文は M4 Max 相当のノート PC で計測）。クラウドの CPU インスタンス。
- 周辺: 証明の保管と検証の API、監査ログ、場合により Confidential Computing（TEE）との組み合わせ。

## 7. 規模の分類

**small**。ソフトウェアだけで作れて専用ハードウェアは要らない。論文の計測もノート PC なので、数人のチームで MVP を作ること自体はできる。ただし暗号の実装を外部に安全性レビューしてもらう費用と期間は別に要る。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 海外のロールアップでは証明の需要がはっきりしている。日本の企業の監査・規制報告で、計算の証明にお金を払う需要は確認できなかった | https://boundlessfdn.org/blog/real-economics-of-proving / https://www.fsa.go.jp/news/r8/sonota/20260724-4/20260724.html |
| 市場規模と成長 | △ | ZKP 市場は 13億ドル前後（2024〜2025）、CAGR 22〜31%。ただし汎用の証明生成は単価がコモディティ化している | https://www.grandviewresearch.com/industry-analysis/zero-knowledge-proof-market-report / https://www.thebusinessresearchcompany.com/report/zero-knowledge-proofs-market-report |
| 競合と差別化 | × | 速度の優位は Microsoft の論文の成果で、資金のある OSS の zkVM に取り込まれうる。日本で既存のものでは足りない顧客を出典で示せなかった | https://eprint.iacr.org/2026/2423 / https://blog.succinct.xyz/series-a/ |
| 技術の成熟度（TRL） | × | TRL 3〜4 の目安。公式コードは未公開。作り直し実装は 3,000 倍遅く、安全性のレビューもなく、「保護に使うな」と明記している | https://github.com/tangle-discovery/magnetar-rust / https://www.microsoft.com/en-us/research/project/proof-based-general-purpose-computing/ |
| 必要な資金と期間 | △ | 開発は少人数でできるが、暗号の監査、性能を論文並みにすること、企業向けの PoC に時間がかかる。具体的な額の出典はない | — |
| 規制・法務 | △ | 証明で私有データを公開せずに済むので、個人情報の面ではむしろ利点がある。暗号資産向けに展開する場合は資金決済法などの規制が関わる。輸出管理で暗号の該否確認が要る可能性がある（未確認） | https://atmarkit.itmedia.co.jp/ait/articles/2512/08/news045.html |
| 知財とライセンス | △ | 論文は CC BY。公式コードとそのライセンスはない。Microsoft の特許の有無は確認できなかった。先行の Nova は MIT | https://eprint.iacr.org/2026/2423 / https://github.com/microsoft/Nova |
| 販売チャネル | △ | 国内の金融・官公庁向けには SIer との組み方が要る。NTT など大手が自前で研究している | https://businessnetwork.jp/article/22969/ |
| 収益性（単価・継続性） | △ | 証明を作るだけでは単価が極めて低い（10億サイクル 0.04ドル未満）。継続収益はサポートや業務への組み込みで作る必要がある | https://boundlessfdn.org/blog/real-economics-of-proving |
| 主なリスクと打ち手 | △ | リスク: Microsoft 自身の製品化、OSS 各社の取り込み、実装の安全性。打ち手: 公式コードの公開を待ち、特定の業務（AI エージェントの方針順守の証明など）で設計パートナーを 1 社見つけてから再検討する | https://www.microsoft.com/en-us/research/blog/proof-based-general-purpose-computing-with-magnetar/ |

**結論: no-go**。× が 2 つある（競合と差別化、技術の成熟度）。研究そのものの新しさは大きいが、事業として使える実装とライセンスがまだなく、日本で既存の zkVM では足りない顧客を出典で示せなかった。公式コードの公開（ライセンスつき）と、国内で計算の証明にお金を払う顧客の具体例が出てきたら再検討する価値がある。
