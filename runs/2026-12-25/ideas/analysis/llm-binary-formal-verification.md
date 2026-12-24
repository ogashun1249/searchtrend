# LLM によるバイナリの形式検証（Amazon Science）: 事業化の検証

判定: **no-go** / 規模: **small**

LLM によるバイナリ全体の証明は本物の進歩だが、標準の暗号ライブラリでは証明が無料で公開されている。公開証明にない Cortex-M や改造版には技術的な空きがあるものの、そこに費用を払う顧客を出典で確かめられなかった。受託大手は正しさ自体が買われにくいと述べ、認証側にも証明を求める記述が見つからないため no-go とする。

想定した事業: 耐量子暗号を組み込む機器・決済端末・ブートローダーのベンダーに、出荷するバイナリが標準どおりで安全だという証明を短期間で提供する。

## 1. 研究の中身

Amazon の自動推論グループが2026年12月16日に技術ブログで公表した。査読論文ではない。

- 何が新しいか: コンパイル後のバイナリ全体を、LLM（Claude Opus 5.5）が FIPS 203 / 204 の形式仕様に照らして証明した。従来は手書きの機械語ルーチンを関数ごとに証明していた。 https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level
- 結果: 11個のバイナリで、仕様の形式化に数時間、証明は各1〜2日。最適化が強いものでも各3日以内。 https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level
- 証明した性質: 正しさ、メモリの安全、秘密に依存する分岐やメモリアクセスがないこと。 https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level
- 公開物: 証明は nativity として公開済み。表にはコンパイル版16件と手書きアセンブリ版3件があり、RV32IM も含む。ブログの「11個」と数が合わない理由は確認できていない。 https://github.com/hol-light-family/nativity/blob/main/mlx-native/README.md
- 残る前提: memcpy、memset、乱数生成の動作は仮定のまま。転記とバイナリの一致確認など、CI に入らず手で行う検査もある。 https://github.com/hol-light-family/nativity/blob/main/mlx-native/README.md
- 限界: 電力や電磁波のサイドチャネル、故障注入は mlkem-native の対象外。 https://github.com/pq-code-package/mlkem-native 著者も、どこまで一般化できるかはまだ明らかでないとする。 https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level
- ライセンス: nativity と s2n-bignum は Apache-2.0 / ISC / MIT 系。 https://github.com/hol-light-family/nativity https://github.com/awslabs/s2n-bignum 特許は未調査。

### 評価実験の中身

**(1) 全体バイナリの証明（用途との一致: partial）**
- 問題: 入力は C のライブラリを GCC と Clang で複数の最適化設定でコンパイルしたバイナリ。出力は、FIPS 203 / 204 の形式仕様どおりに計算し、許されたメモリだけに触れ、秘密情報に依存する分岐やメモリアクセスがないことの、HOL Light で検査できる証明。
- 比べた条件: コンパイラ、最適化設定、対象ライブラリを変えて、証明が完成するかと所要日数を見た事例報告。モデルや人の関与を変えた対照実験ではない。『手作業では1年超』は mlkem-native の手書きルーチンを関数単位で証明した過去の実績で、今回のバイナリ全体とは対象の範囲が違う。
- 原文: "Claude took a few hours to formalize the specifications and a day or two to prove each binary." https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level
- 用途との違い: バイナリを標準仕様に照らして証明する作業は同じだが、対象は仕様が公開され既存の証明も再利用できる自社保守の暗号ライブラリで、他社が改造したファームウェアや Cortex-M では示されていない。

**(2) LLM が書いた ML-KEM の速度（用途との一致: different、判定の根拠に使わない）**
- 問題: 入力は FIPS 203 の仕様と、アセンブリで1つのプログラムとして書くという依頼。出力は証明付きの ML-KEM 実装で、処理の速さを測る。
- 比べた条件: Arm、AVX2、AVX-512 向けに LLM が書いた実装と、最適化済みの mlkem-native の速さ。書き方のほかにハッシュ計算のまとめ方も変わっており、証明の有無の効果を比べたものではない。
- 原文: "about 1.2 to 1.6 times as fast as the already highly optimized baseline" https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level
- 用途との違い: 速度の最適化であり、顧客が出荷するバイナリの正しさを確かめる用途ではないため判定の根拠に使わない。

## 2. 市場

形式検証サービスだけの市場規模は、信頼できる出典を見つけられなかった。下は耐量子暗号市場の全体で、この事業が取れる金額ではない。

| 出典 | 数字 | 範囲 |
|---|---|---|
| MarketsandMarkets | 2026年 6.0億ドル → 2031年 38.0億ドル（年平均成長率 44.5%） https://www.webull.com/news/15820564799696896 | 世界の耐量子暗号全体 |
| Mordor Intelligence | 2025年 8.8億ドル → 2030年 46.0億ドル（年平均成長率 39.27%） https://www.mordorintelligence.com/industry-reports/post-quantum-cryptography-market | 同上 |

- 追い風: 日本政府は政府機関の移行を原則2035年までとし、2026年度に工程表を作る方針。 https://atmarkit.itmedia.co.jp/ait/articles/2512/08/news045.html
- 追い風: EU サイバーレジリエンス法は2027年12月11日に全面適用。 https://digital-strategy.ec.europa.eu/en/factpages/cyber-resilience-act-implementation
- 取れる市場（SAM）: 自社で ML-KEM / ML-DSA を改造または独自実装し、公開証明にない CPU・コンパイラ設定で出荷する企業。標準ライブラリをそのまま使う企業や、暗号 IP を買う企業は外れる。社数の出典はない。

## 3. 競合と実装例

| 相手 | 状況 | この研究を使った時の違い |
|---|---|---|
| nativity（OSS） | 3種の命令セットの証明を無料公開 https://github.com/hol-light-family/nativity/blob/main/mlx-native/README.md | 掲載のない設定、改造版、Cortex-M に限られる |
| Theorem + Anthropic | 123ライブラリの RISC-V バイナリで、64MB 未満の入力でクラッシュしないことなどを証明。他の OSS にも提供すると表明 https://www.anthropic.com/research/formal-verification | 暗号標準への準拠まで証明する点。手法の差はない |
| Google DeepMind | Signal の中核を4週間で検証 https://deepmind.google/blog/introducing-alphaproof-code/。報道では5人、64ビット Arm バイナリが対象で、タイミングは対象外 https://hwbusters.com/news/google-deepminds-alphaproof-code-verifies-signals-encryption-all-the-way-down-to-arm-machine-code/ | 定数時間の証明。ただし nativity が既に扱う |
| Galois | Apple、AWS 向けの実績 https://security.apple.com/blog/formal-verification-corecrypto https://galois.com/articles/what-works-and-doesnt-selling-formal-methods | 国内対応。需要の根拠は未確認 |
| PQShield | 組み込み向け暗号 IP。Microchip などで採用 https://pqshield.com/。5KB 未満の RAM で動く版は決済端末も対象 https://quantumcomputingreport.com/pqshield-launches-ultra-compact-pqc-implementation-for-embedded-systems/amp/。シリーズBで3,700万ドルを調達 https://www.mordorintelligence.com/industry-reports/post-quantum-cryptography-market | 自作コードを対象にできる。ただし顧客は IP の購入で済ませられる |
| &Truth / Axiom | 7,000万ドル https://unite.ai/and-truth-raises-70m-seed-to-build-universal-verification-machine-for-code / 2億ドル https://siliconangle.com/2026/03/12/verifiable-ai-startup-axiom-raises-200m-prove-ai-generated-code-safe/ を調達 | 暗号と CPU への特化 |

**参入の余地はあるか。** 技術的な空きはある。s2n-bignum の命令モデルは arm、x86、riscv のディレクトリで、Cortex-M（Thumb-2）用の名前のファイルは見当たらない（ファイル名の検索による確認）。 https://github.com/awslabs/s2n-bignum mldsa-native の Armv8.1-M 版も実験段階で、C の検証の対象から外れている。 https://github.com/pq-code-package/mldsa-native バイナリの証明はビルドごとに必要なので、改造版の証明も公開物では代用できない。 https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level

足りないのは「誰が払うか」の裏づけである。Cortex-M 向けの証明を求める企業、調達要件、発注の実例は見つからなかった。

## 4. ビジネスモデル

- ツールの月額 + 個別見積もりの検証: Certora（AutoProver Pro は月120ドル + 使用量、Enterprise は月3,000ドルから。形式検証は個別見積もり。主な対象はスマートコントラクト） https://www.certora.com/pricing
- 専門家による受託: Galois（AWS LibCrypto の証明、Apple 向けの変換ツール開発） https://security.apple.com/blog/formal-verification-corecrypto
- 検証済み・評価済みの暗号 IP のライセンス: PQShield（Microchip、Lattice などで採用） https://pqshield.com/

- 払う人: 暗号ライブラリの提供元、または機器メーカーの製品セキュリティ部門を想定。支払額の実例はなく、金額は置かない。
- 粗利: 主な原価は専門家の時間、LLM の利用料、再検査の計算資源。証明には数億トークンかかる場合がある。 https://www.anthropic.com/research/formal-verification
- 立ち上げの順番（もし再検討するなら）: 有償の試行を1社と契約 → 既存3種の命令セットで改造版を証明 → 需要を確かめてから Cortex-M のモデルを作る。

## 5. 提供の形

- CI 連携の証明サービス: 暗号ライブラリの開発者がビルドを変えるたびにバイナリを送り、証明と前提の一覧を受け取る
- 受託の検証 + 報告書: 決済端末やブートローダーの開発部門が、改造した ML-KEM / ML-DSA の出荷版を確かめる
- 証明の再検査と前提の監査: 他社の証明を独立した検査器で再生し、証明されていない範囲を日本語で説明する

## 6. 技術スタック

- LLM（ブログでは Claude Opus 5.5）と証明用のエージェント
- HOL Light + s2n-bignum（Arm、x86-64、RISC-V の命令モデル）
- nativity の FIPS 203 / 204 仕様と補題
- 独立検査器 HolLean / HOLTrace
- CBMC、valgrind、ACVP / Wycheproof テスト
- 多コアのサーバー（64コア機で1ビルドの再検査に約20分〜3時間）
- Cortex-M に広げる場合は Thumb-2 の命令モデルと実機照合

再検査の時間の出典: https://github.com/hol-light-family/nativity/blob/main/mlx-native/README.md

## 7. 規模の分類

**small**。土台の OSS と証明が公開されており、既存の命令セットなら少人数で試作できる見込み。専用の設備も要らない。ただし Cortex-M の命令モデルを自作すると必要な人材と期間が増える。その費用の出典はない。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | × | 正しさの証明にお金を払う組み込み企業を確かめられなかった。受託大手の Galois の担当者は、正しさ自体は買われにくく、購買に効くのは認証試験だと書く。その FIPS 140-3 の実装ガイダンスにも、形式証明を求める・試験の代わりに認める記述は見つからなかった（語の検索による確認） | https://galois.com/articles/what-works-and-doesnt-selling-formal-methods |
| 市場規模と成長 | △ | 耐量子暗号全体は伸びる予測だが、証明サービスに使われる金額の出典はない | https://www.webull.com/news/15820564799696896 |
| 競合と差別化 | △ | 公開済みの証明は特定の版・設定・3種の命令セットに限られ、Cortex-M や改造版には技術的な空きがある。ただしその空きに払う顧客の出典がなく、Theorem や DeepMind も同じ方向に進んでいる | https://github.com/hol-light-family/nativity/blob/main/mlx-native/README.md |
| 技術の成熟度（TRL の目安） | △ | 公開ライブラリでは実証済み（目安 TRL 5〜6、当方の見立て）。第三者のファームウェアでは未実証（目安 TRL 3〜4）。Amazon 自身も一般化できる範囲は不明とする | https://www.amazon.science/blog/trusting-the-bytes-automated-formal-verification-at-the-machine-code-level |
| 必要な資金と期間 | △ | 既存の3種の命令セットなら少人数で試作できる見込み。Cortex-M は命令モデル作りと実機照合が先に要る。費用の実測値はなく、証明には数億トークンかかる場合がある | https://www.anthropic.com/research/formal-verification |
| 規制・法務 | △ | EU サイバーレジリエンス法は2027年12月11日に全面適用だが、形式証明を義務づける出典は確認できない。暗号技術の輸出管理への該当性は未確認 | https://digital-strategy.ec.europa.eu/en/factpages/cyber-resilience-act-implementation |
| 知財とライセンス | ○ | nativity と s2n-bignum は Apache-2.0 / ISC / MIT 系で商用利用の障害は小さい。特許は未調査 | https://github.com/awslabs/s2n-bignum |
| 販売チャネル | △ | 認証試験機関や半導体ベンダー経由が考えられるが、提携の実例は確認できない。国内では NTTテクノクロスのようなライブラリ提供元が先に顧客を持つ | https://monoist.itmedia.co.jp/mn/articles/2611/13/news045.html |
| 収益性（単価・継続性） | △ | ビルドごとに証明が要るため継続課金の理屈は立つ。一方、バイナリ証明の価格の実例はなく、LLM の進歩と無料公開で単価は下がりやすい | https://www.certora.com/pricing |
| 主なリスクと打ち手 | △ | 検証済みをうたうライブラリでも、仕様や証明の側を含む13件の脆弱性が報告された。前提の一覧と独立した再検査で説明責任を果たす必要がある | https://eprint.iacr.org/2026/192 |

× は「顧客の課題の強さ」。補足は次のとおり。

- Galois の担当者は "Correctness Doesn't Matter" という見出しで、商談の大半では顧客に役立つ形式手法の案件が見つからないと書いている。2025年5月の記事で、LLM による費用低下の前の経験である点は割り引く必要がある。 https://galois.com/articles/what-works-and-doesnt-selling-formal-methods
- 実務者への聞き取り調査でも、費用対効果が合わない場合が多いことが障壁に挙がる。 https://arxiv.org/html/2510.20514v2
- FIPS 140-3 の実装ガイダンスは、アルゴリズム実装を対象の動作環境ごとに試験するよう求める。形式証明に触れた箇所は語の検索では見つからなかった。 https://csrc.nist.gov/csrc/media/Projects/cryptographic-module-validation-program/documents/fips%20140%2D3/FIPS%20140%2D3%20IG.pdf
- 検証済みをうたう暗号ライブラリの事例研究では、13件の脆弱性のうち4件が検証済みの仕様・証明の側にあった。 https://eprint.iacr.org/2026/192

### 判定を見直す条件

- Cortex-M などの改造版について、証明に費用を払う企業を1社以上確かめられた時。
- 認証制度や大口の調達要件が、形式証明を証拠として認めた時。

### 確かめられなかったこと

- バイナリ証明サービスの価格と、国内の組み込み企業の需要。
- 1件の証明にかかった LLM の費用と、人が関与した時間（ブログは "minimal human guidance" とだけ書く）。
- 第三者のファームウェアでの再現性。証明は当方では再実行していない。
- 特許、暗号技術の輸出管理への該当性。
