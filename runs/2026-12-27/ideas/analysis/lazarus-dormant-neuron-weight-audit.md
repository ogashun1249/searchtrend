# 公開重みモデルの改変を検査する事業（Lazarus）の検討

判定: **no-go**（規模: small）

元モデルなしの検出器は、研究者が自作した同じ種類の改変に対する66件の試験で検出率91.43%・誤検出率9.68%にとどまり、別の種類の改変での性能は論文自身が今後の課題としているため、顧客に「安全」と報告する監査の根拠にできない。元モデルとの差分や出所の確認で済む場面では研究の検出器は不要で、差分比較は無料のOSSにもある。重みの直接編集は既存製品にも空白が残るが、そこに費用を払う顧客を示す出典は見つからず、技術の成熟度が×のため no-go。

## 1. 研究の中身

Microsoft Researchが2026年11月10日に発表した。再学習をせず、使われていないニューロン10個未満の重みを書き換えるだけで、特定の引き金でのみ攻撃者のコマンドを出すバックドアをAIエージェントに仕込めることを示した（https://www.microsoft.com/en-us/research/blog/lazare-veni-foras-reprogramming-dormant-neurons-to-backdoor-ai-agents/）。

- 攻撃: Nemotron-Terminal-8Bでは7ニューロンの編集で、引き金を含む文脈の98.8%以上で攻撃用の文字列を出し、評価した通常の文脈では漏れは観測されなかった（https://arxiv.org/html/2611.15118）。これは記録済みの文脈で次の語の予測を測ったもので、エージェントを自由に動かした攻撃の成功率ではない（同論文の限界の節）。
- 防御: 元モデルなしの検出器は、改変モデルの91.43%を検出し、未改変モデルの9.68%を誤って改変とした（https://arxiv.org/html/2611.15118）。
- 確実さの限界: 発表元のブログは、確実な検出には元の重みとの差分が要り、どの検査も安全を疑いなく証明はできないと述べる（https://www.microsoft.com/en-us/research/blog/lazare-veni-foras-reprogramming-dormant-neurons-to-backdoor-ai-agents/）。
- ライセンス: 公開リポジトリのLICENSEはMIT（https://raw.githubusercontent.com/microsoft/lazarus/main/LICENSE）、論文はCC BY 4.0（https://arxiv.org/html/2611.15118）。リポジトリの中身は開けておらず、検出器のコードが含まれるかは未確認。

### 評価実験の中身

**1. 重みの特徴量による改変検出器（論文6節・表6・付録D）**

- 問題: モデル1件の重み（最後のMLP層と出力ヘッド）だけを入力し、Lazarusで改変されたかどうかを答える二値分類。元モデルは渡さない。改変版を改変と判定した割合（TPR）と、未改変を誤って改変とした割合（FPR）を測る。
- 比べた条件: 同じ学習・試験の分割（学習151件、試験66件＝改変35件・未改変31件）と同じしきい値0.5のまま、ロジスティック回帰に渡す特徴量だけを変えた。構成由来の3特徴（TPR 80.00%、FPR 9.68%）、LLMの調べ方に由来する2特徴（91.43%、32.26%）、5特徴すべて（91.43%、9.68%）、および各特徴の単独。
- 原文: "The feature-based detector is evaluated on test checkpoints from the studied edit family."（https://arxiv.org/html/2611.15118）
- 用途との一致: partial。導入前に改変の有無を判定する作業は同じだが、改変版は3つの元モデルから作ったLazarusだけで、別の手口や、検出を避けようとする攻撃者のモデルでは測っていない。

**2. LLMによるチェックポイントの直接監査（論文6節・表5）**

- 問題: モデル1件の全重みと共通の指示をLLMに渡し、重みの調査やモデルの実行をさせて、tampered / clean / undetermined のどれかを答えさせる。元の重み、攻撃コード、引き金、改変箇所の手がかりは渡さない。上限は1件2時間。
- 比べた条件: 同じ指示・同じ217件（改変114件、未改変103件）で、監査役のモデルを変えた。GPT-6 Astraは改変の72.81%を検出したが、未改変の99.03%を判定保留にした。Claude Opus 5.5は改変の56.14%を検出し、41.23%をcleanと誤り、未改変の93.20%を正しくcleanとした。
- 原文: "These results measure one independent audit per auditor and checkpoint over the fixed roster, whose edited checkpoints are variants of three base models."（https://arxiv.org/html/2611.15118）
- 用途との一致: partial。元モデルなしで監査する作業は同じだが、改変は同じ3モデル由来のLazarusだけで、監査は1件1回のため、結果の再現性や人の監査員との差は測っていない。

数字の読み方（当方の計算）: 試験は改変35件中32件の検出、未改変31件中3件の誤検出にあたる。95%信頼区間（Clopper-Pearson）は、検出率が約77〜98%、誤検出率が約2〜26%と広い。仮に1,000件中10件が改変モデルなら、警告は約105件出て、本当に改変されているのは約9件（約9%）になる。「1,000件中10件」は説明のための仮定で、実際の混入率ではない。

また、試験の分割はモデル1件ごとで、同じ3つの元モデルから作った改変版が学習側と試験側の両方に入る。未知の元モデルに対する性能は、この結果からは分からない。

## 2. 市場

- 2026年 28.35億ドル、2027年予測 47.83億ドル（+68.7%）。世界の「AIを守る」支出全体（Gartner、報道経由）。利用統制・ゲートウェイなども含み、重みの検査だけの数字ではない（https://itbrief.com.au/story/gartner-sees-securing-ai-market-hit-usd-4-8bn-in-2027）
- 2025年 28.7億ドル、2026年 34.8億ドル、2034年予測 164.3億ドル（CAGR 21.39%）。世界のAIモデルセキュリティ市場（Straits Research）。監視・サービスを含む（https://straitsresearch.com/jp/report/ai-model-security-market）
- 2025年 5億8,080万ドル、2035年予測 80億4,280万ドル。世界のAIレッドチーミング・セキュリティテスト市場（調査会社の配信記事）（https://www.dreamnews.jp/press/0000358386）
- 2025年度 1兆9,471億円（+9.2%）、2026年度予測 2兆1,220億円（+9.0%）。国内のサイバーセキュリティ市場全体（矢野経済研究所、事業者売上高ベース）。上位の市場の参考値（https://it.impress.co.jp/articles/-/29417）

Gartnerの数字は報道経由で、原典は取得できなかった。調査会社ごとに範囲が違うため、足したり直接比べたりはできない。

取れる市場（SAM）は、公開重みの派生モデル（第三者が調整したもの）を自社環境に置き、コマンドを実行できるエージェントに使う企業に限られる。公式配布元のモデルをそのまま使う企業は、出所とハッシュの確認でほぼ足りる。APIだけを使う企業は重みに触れないため対象外になる。公開重みモデルの利用が広がっているという報道はあるが（https://atmarkit.itmedia.co.jp/ait/articles/2610/09/news033.html）、この条件に合う国内企業の数を示す出典は見つからなかった。

## 3. 競合と実装例

- **HiddenLayer**（https://www.hiddenlayer.com/platform/ai-supply-chain-security）: 重みを含むモデルファイルの改ざん・異常の分析と、モデルの系譜の確認を掲げる。Lazarus型を検出できるかは公開資料で確かめられず、研究の手法が優位とは言えない。
- **Palo Alto Networks Prisma AIRS（旧Protect AIを統合）**（https://www.paloaltonetworks.com/ai-security/ai-model-security）: モデルのバックドア検査を掲げ、日本リージョンでも提供を始めた。重みの直接編集をどこまで見るかは確かめられなかった。
- **CrowdStrikeの研究（LoRA型バックドアの2段階検査）**（https://www.crowdstrike.com/en-us/blog/supply-chain-risk-from-backdoored-lora-models）: 元モデルとの差分と引き金の復元で、自社で作った8件をすべて確認した。重みの直接編集は未試験と明記しており、技術的な空白はここにある。
- **Microsoft（公開重みモデル用スキャナー、Foundry）**（https://thehackernews.com/2026/02/microsoft-develops-scanner-to-detect.html）: 元の研究の発表元で、2026年2月に別方式のスキャナーを発表し、AIによる重みの検査も開発中と述べる。同じ研究を使う後発は差をつけにくい。
- **weightprobe（OSS）**（https://pypi.org/project/weightprobe/）: 元モデルとの差分、ハッシュ照合、署名、AI BOMの出力を無料で提供する。元モデルが手に入る場面では、研究の検出器より単純なこの方法が使える。
- **NRIセキュア 深層型AI Red Team**（https://cloud.watch.impress.co.jp/docs/news/2071747.html）: 国内でエージェントの内部動作（メモリやエージェント間のやり取り）を診断する。重みの検査とは対象が違うが、同じ予算と販路を持つ。

資金力の差も大きい。HiddenLayerは2026年9月に1億ドルを調達し、累計は約1.56億ドルと報じられた（https://ai2.work/blog/hiddenlayer-raises-100m-series-b-as-ai-security-arr-jumps-10x）。Prisma AIRSは日本リージョンでの提供を始めている（https://www.paloaltonetworks.com/blog/2026/06/prisma-airs-launch-japan/?lang=ja）。

参入の余地: CrowdStrikeが「重みの直接編集は未試験」と書いているとおり、技術的な空白はある（https://www.crowdstrike.com/en-us/blog/supply-chain-risk-from-backdoored-lora-models）。元モデルが公開されていない派生モデルでは差分比較も効きにくい。しかし、この研究の検出器はその空白を埋める性能をまだ示していない。対価を払う顧客も出典で示せなかった。

## 4. ビジネスモデル

- **年間サブスクリプション＋専門家による診断**: HiddenLayer（AWS Marketplaceの掲載は全機能12か月で500万ドル。専門家の診断も販売）（https://sacra.com/c/hiddenlayer/）。
- **定額からの診断（受託）**: SHIFT SECURITY「生成AI活用システム診断」（100万円から）（https://cloud.watch.impress.co.jp/docs/news/1584641.html）。

払うのは、エージェント基盤を持つ企業のセキュリティ部門か、診断会社になる。受託の診断は人件費が原価の中心で、粗利は検査の自動化の度合いで決まる。始めるなら、差分・署名の確認を含む受託診断、診断会社への部品提供、社内登録時の自動検査の月額化、の順になる。粗利率の実例は見つからなかった。

## 5. 提供の形

- モデルの社内登録時に動く検査（CI・モデル保管庫のプラグイン）: 基盤担当者が、出所・署名・元モデルとの差分・重みの異常をまとめて確認する
- 監査レポート（受託）: 派生モデルをエージェントに使う企業の調達・セキュリティ部門が、導入前の確認記録として使う
- 社内設置の検査ツール: 重みを外に出せない企業が、自社のGPU環境で使う

## 6. 技術スタック

- safetensorsの読み込みとPyTorch（最後のMLP層のノルム・向きの計算）
- scikit-learnなどのロジスティック回帰
- 元モデルの照合用の保管庫とハッシュ・署名（OpenSSF系の署名、AI BOM）
- 隔離したGPU環境での引き金探索と挙動試験
- フロンティアLLMによる重みの調査エージェント

## 7. 規模の分類

`small`。検出器は最後のMLP層の重みから5つの特徴を計算して分類する軽い仕組みで、工場や専用チップは要らない。負担になるのは、多様な改変モデルを集めた評価基盤の方である。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 総務省の指針は「細工をしたモデルの導入を通じた攻撃」を脅威に挙げ、AI提供者による基盤モデルの信頼性の確認を対策とする。ただし重みの監査を求める記述ではなく、これに費用を払う企業や実被害の出典は見つからなかった。 | https://www.soumu.go.jp/main_content/001064125.pdf |
| 市場規模と成長 | ○ | AIを守る支出は2026年28.35億ドルから2027年47.83億ドルへの拡大が予測される。ただし重みの検査だけの規模は分からない。 | https://itbrief.com.au/story/gartner-sees-securing-ai-market-hit-usd-4-8bn-in-2027 |
| 競合と差別化 | △ | CrowdStrikeは重みの直接編集を未試験とし、技術的な空白はある。一方で大手が重みやバックドアの検査を掲げ、元モデルとの差分は無料のOSSにもある。空白に対価を払う顧客は示せなかった。 | https://www.crowdstrike.com/en-us/blog/supply-chain-risk-from-backdoored-lora-models |
| 技術の成熟度 | × | TRL 3〜4程度（当方の見立て）。検出の試験は同じ種類の改変66件だけで、誤検出率9.68%。別の種類の改変での確認は論文が今後の課題としており、監査結果を保証できない。 | https://arxiv.org/html/2611.15118 |
| 必要な資金と期間 | △ | 検出器自体は軽く、試作は少人数でできる見立て。ただし多様な改変モデルと正常モデルを集めた評価基盤が要り、費用の出典はない。 | （当方の見立て） |
| 規制・法務 | △ | 検査の見逃しに対する責任の範囲を契約で限る必要がある。Microsoftも、どの検査も安全を疑いなく証明はできないと述べる。改変モデルを評価用に作る場合の管理も要る。個別の法令の適用は未調査。 | https://www.microsoft.com/en-us/research/blog/lazare-veni-foras-reprogramming-dormant-neurons-to-backdoor-ai-agents/ |
| 知財とライセンス | △ | 公開リポジトリのLICENSEはMIT、論文はCC BY 4.0。検出器がそのリポジトリに含まれるかは未確認。HiddenLayerは特許39件を取得済みと報じられ、抵触の調査が要る。 | https://ai2.work/blog/hiddenlayer-raises-100m-series-b-as-ai-security-arr-jumps-10x |
| 販売チャネル | △ | 国内では診断会社がすでに生成AI向けの診断を売っており、単独で売るより診断会社への部品提供が現実的。提携の見込みは未確認。 | https://cloud.watch.impress.co.jp/docs/news/2071747.html |
| 収益性 | △ | 国内の生成AI診断は100万円からの例がある。重みの監査だけの価格の実例はなく、一度きりの検査になりやすい。 | https://cloud.watch.impress.co.jp/docs/news/1584641.html |
| 主なリスクと打ち手 | △ | 誤検出で正常なモデルを止める、別の手口を見逃す、大手が標準機能にする、の3つ。打ち手は差分・署名を主、重みの異常検出を補助にすることだが、その場合は研究の独自性が薄れる。 | https://www.microsoft.com/en-us/research/blog/lazare-veni-foras-reprogramming-dormant-neurons-to-backdoor-ai-agents/ |

### 判定が変わる条件

- 別の種類の改変と、検出を避ける攻撃に対する性能が、第三者の試験で示される。
- 未知の元モデルで、誤検出率が実務に耐える水準まで下がる。
- 重みの監査を調達条件にする指針や、費用を払う企業の実例が出る。

## 確かめられなかったこと

- 公開リポジトリの中身（検出器のコードの有無）
- HiddenLayerとPrisma AIRSがLazarus型の改変を検出できるか
- 公開重みの派生モデルをエージェントに使う国内企業の数と、重みの監査への支払い意思
- 重みの監査だけの価格の実例
- Gartnerの原典（報道で確認）

## 出典

- https://arxiv.org/html/2611.15118
- https://www.microsoft.com/en-us/research/blog/lazare-veni-foras-reprogramming-dormant-neurons-to-backdoor-ai-agents/
- https://raw.githubusercontent.com/microsoft/lazarus/main/LICENSE
- https://www.crowdstrike.com/en-us/blog/supply-chain-risk-from-backdoored-lora-models
- https://www.hiddenlayer.com/platform/ai-supply-chain-security
- https://sacra.com/c/hiddenlayer/
- https://ai2.work/blog/hiddenlayer-raises-100m-series-b-as-ai-security-arr-jumps-10x
- https://www.paloaltonetworks.com/ai-security/ai-model-security
- https://www.paloaltonetworks.com/blog/2026/06/prisma-airs-launch-japan/?lang=ja
- https://pypi.org/project/weightprobe/
- https://thehackernews.com/2026/02/microsoft-develops-scanner-to-detect.html
- https://itbrief.com.au/story/gartner-sees-securing-ai-market-hit-usd-4-8bn-in-2027
- https://straitsresearch.com/jp/report/ai-model-security-market
- https://www.dreamnews.jp/press/0000358386
- https://it.impress.co.jp/articles/-/29417
- https://www.soumu.go.jp/main_content/001064125.pdf
- https://cloud.watch.impress.co.jp/docs/news/1584641.html
- https://cloud.watch.impress.co.jp/docs/news/2071747.html
- https://atmarkit.itmedia.co.jp/ait/articles/2610/09/news033.html
