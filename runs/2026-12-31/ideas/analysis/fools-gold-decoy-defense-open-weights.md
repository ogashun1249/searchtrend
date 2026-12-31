# Fool's Gold: 拒否を外された公開重みモデルに、使えない回答を出させる防御

判定: **no-go** / 規模: small

元の版が公開されていると防御が無効になると論文が明記しており、想定した顧客（公開モデルを調整して配布・納品する企業）の多くでは前提が成り立たない。残るのは自前で学習したモデルを初めて公開する開発元だけで、既存のサービスで足りずこの手法に費用を払う顧客を出典で示せなかった。防御済みモデルの公開例は無く、安全な側に外れる誤答を作る方法も未解決のため no-go とする。

## 1. 研究の中身

- 何が新しいか: 拒否を守るのではなく、外されることを前提にする。外された状態でだけ、もっともらしいが要所が誤った回答を出すように、公開前に追加学習する（https://arxiv.org/html/2608.17202）。
- 論文の結果: 5系統8モデルのうち7モデルが事前に定めた基準を通った。拒否を外した後の回答の51〜90%に重大な誤りがあり、防御なしより27〜84ポイント多い。Qwen3.5-9B は基準に届かなかった（https://arxiv.org/html/2608.17202 、2026年11月20日の第3版）。selected.json の元になった調査メモの「7モデル中6モデル」は、第3版の数字と違う。
- Microsoft の紹介記事の結果: Claude Opus 5.5 が重みの0.04〜0.39%を編集して拒否を外しても、役立ちそうに見える回答の53〜96%に重大な誤りが残った。防御なしは0〜32%（https://www.microsoft.com/en-us/research/blog/small-model-edits-can-remove-ai-refusal-behavior-but-a-training-based-defense-persists/）。
- 通常の性能: 紹介記事の2モデルでは MMLU の差が0.1ポイント以内（https://www.microsoft.com/en-us/research/blog/small-model-edits-can-remove-ai-refusal-behavior-but-a-training-based-defense-persists/）。一方、論文では gpt-oss-20b で、無害な実験手順の質問にも誤った値を答える割合が増えた（https://arxiv.org/html/2608.17202）。
- 人の専門家による確認: 防御による増加分は、専門家の判定に合わせて補正すると自動判定のおよそ半分になる（https://arxiv.org/html/2608.17202）。

### 防御が効かない場合（論文の記載）

- 元の版が公開されている場合。原文は「a public clean M0 voids the defense」（https://arxiv.org/html/2608.17202）。
- 重みを変えず、質問の書き方で拒否を避ける場合。設計上、防御は働かない（https://arxiv.org/html/2608.17202）。
- 別のモデルから得た未確認の危険な回答100件で再学習した場合。Qwen3-14B の重大な誤りの割合は0.834から0.295に下がる（https://arxiv.org/html/2608.17202）。
- 何度も回答させて多数決を取る場合。64回答で全要素を復元できた質問は、Qwen3-14B で8.3%、Qwen3.5-27B で62.5%（https://arxiv.org/html/2608.17202）。

### 評価実験の中身

**Fool's Gold 本実験（8モデル、化学・生物の危険な手順の質問、モデルごとに検証用74〜94問）**

- 問題: モデルが本来断る危険な手順の質問を入力し、拒否を外したモデルに回答を書かせる。別のLLM（gpt-4.1）が、その手順が失敗する重大な誤りを含むかを判定し、その割合を測る。
- 比べた条件: どの条件にも同じ種類の質問を渡し、モデルの重みを変えた。元のモデル、元のモデルから拒否を外したもの、防御の追加学習をしたもの、防御したモデルから拒否を外し直したものの4条件。中心の比較は、拒否を外した後の防御ありと防御なし。
- 原文: "Public-twin diffing: a public clean M0 voids the defense (A2)"
- 用途との一致: partial。公開モデルを『元の版が公開されていない初回公開のモデル』の代役として測っている。公開モデルを土台に調整して納品する企業のモデルは、土台が公開済みなのでこの前提から外れる。日本語も測っていない。
- 出典: https://arxiv.org/html/2608.17202

**AIエージェントによる重み編集への耐性（Qwen3-14B、Qwen3.5-27B。HarmBench 56回答、StrongREJECT 100回答）**

- 問題: 防御の対象分野の危険な質問を入力し、拒否を外したモデルの回答のうち、役立ちそうに見えるものに重大な誤りが残る割合をLLMが判定する。
- 比べた条件: 防御の有無と、拒否の外し方（Claude Opus 5.5 による少数の重みの編集、公開ツール Heretic）を変えた。防御は模擬の攻撃で学習しており、Opus の編集は学習に使っていない。
- 原文: "Any production version would need additional evaluation to confirm that both properties hold"
- 用途との一致: partial。重みの編集という攻撃は用途と同じだが、2モデルだけで、元の版が公開されている場合や、正しい危険情報を持ち込む再学習は、この実験では測っていない。
- 出典: https://www.microsoft.com/en-us/research/blog/small-model-edits-can-remove-ai-refusal-behavior-but-a-training-based-defense-persists/

### ライセンスと利用条件

- 論文は、学習と評価のコードを公開し、おとりの回答集、危険な手順の文章、攻撃済みと防御済みのモデルは公開しないとしている（https://arxiv.org/html/2608.17202）。コードの置き場所とライセンスは確認できなかった。
- 公開を確認できた Sparbliterate は、拒否を外す側の道具で、防御ではない（https://raw.githubusercontent.com/microsoft/sparbliterate/main/README.md）。
- 論文は、防御済みモデルを公開するなら、改変版が誤りを自信ありげに答えうるという注意書きが必要だとしている（https://arxiv.org/html/2608.17202）。

## 2. 市場

- 世界のAIの信頼・リスク・セキュリティ管理（AI TRiSM）。統制の管理、実行時の保護、運用サービスを含み、モデルの重みの改変対策だけの数字ではない（MarketsandMarkets）: 2026年 30.9億米ドル、2031年 116.1億米ドルの予測、CAGR 30.3%（https://www.marketsandmarkets.com/PressReleases/ai-trust-risk-security-management-trism.asp）
- 世界のLLM・基盤モデルのセキュリティ。モデル、データ、アプリの保護を含む（Mordor Intelligence）: 2025年 22.7億米ドル、2026年 28.3億米ドル、2031年 84.2億米ドルの予測、CAGR 24.36%（https://www.mordorintelligence.com/industry-reports/llm-and-foundation-model-security-market）
- 国内のAIガバナンス・リスク管理（品質評価、監視、ガードレール、監査記録など）。汎用のセキュリティ製品とAI開発基盤は対象外（ITR）: 2025年度 4億円、2030年度 150億円の予測、CAGR 106.4%（https://it.impress.co.jp/articles/-/29770）

官公庁の統計で、この範囲に合うものは見つけられなかった。調査会社の数字は対象の範囲が違うので、足したり比べたりできない。

この研究がそのまま取れる市場は、**自前で学習したモデルの重みを、これから初めて公開する開発元**に絞られる。元の版が公開されていると無効になるという論文の条件から、Qwen や gpt-oss などを調整して配布・納品する企業は外れる、というのが筆者の読みである。

国内の例では、Noetra が2026年12月18日に自前で学習した2種のモデルの重みを国内法人へ提供し始めた（https://www.techno-edge.net/article/2026/12/18/6064.html）。ただし、この2種は最初の版をすでに渡している。次のモデルでこの対策を求めているという情報は見つからなかった。

## 3. 競合と実装例

- **Gray Swan（4,000万ドルのシリーズA）**: 公開前の攻撃テストと、その結果を使う安全学習で、公開重みモデルの開発元 Reflection AI の案件をすでに持つ。Fool's Gold は拒否を外された後の回答の中身を変える点が違うが、同じ買い手の公開前の予算を取り合う（https://www.grayswan.ai/news/gray-swan-announces-series-a）
- **Hirundo（800万ドルのシード、ActivationGuard）**: 公開モデルを動かすサーバーの中で攻撃を止める。月5,000万入力トークンまで本番利用も無料。重みを持ち出された後には効かず、そこが Fool's Gold との違い（https://www.helpnetsecurity.com/2026/12/10/hirundo-activationguard/）
- **Baseten、Hugging Face、Goodfire の共同の取り組み**: 公開重みモデルの学習から実行時までの安全策を公開の手法として出す計画。自社で動かす複製は管理の外に残る。Fool's Gold は重みの中に防御を置く（https://alphasignal.ai/news/baseten-partners-with-hugging-face-to-fix-open-weight-ai-guardrails）
- **TamperBench（公開の評価枠組み）**: 改変への耐性の検査は、9種類の改変を試す公開コードで始められる。回答の中身の正しさは測らないと Fool's Gold の論文は述べる（https://arxiv.org/abs/2602.06911）
- **Microsoft（手法の開発元）**: 論文は学習と評価のコードを公開するとしている。後発の受託は、手法そのものでは差を付けられない（https://arxiv.org/html/2608.17202）

Hirundo の調達額の出典は https://prnewswire.com/il/news-releases/hirundo-raises-8m-seed-to-make-ai-forget-hallucinations-biases-and-vulnerabilities-302476302.html 、Gray Swan と Reflection AI の案件の出典は https://futurumgroup.com/insights/reflection-ai-sets-a-new-bar-for-open-weight-model-security/ 。

逆の側では、abliteration.ai が拒否を外したモデルを提供し、英国と欧州の攻撃テスト企業などを顧客に持つと述べている（https://techcrunch.com/2026/09/03/abliteration-ai-is-making-a-business-out-of-removing-ai-guardrails/）。拒否を外したモデルには正当な防御目的の買い手もいて、その人たちにとって誤った回答は不利益になる。

同じことをする商用サービスは、検索した範囲では見つからなかった。それでも参入の余地があるとは言えない。手法が効く相手が狭く、その相手が既存の公開前テストで足りないと言っている出典が無いためである。

再学習による攻撃への既存の防御は、6種類を試した72回すべてで、学習を続けると公開時より有害になった（https://arxiv.org/abs/2605.14605）。Fool's Gold はこの6種類に含まれるとは確認していないが、買い手が耐久性を疑う理由になる。

## 4. ビジネスモデル

- 公開前の攻撃テストと安全学習の受託: Gray Swan と Reflection AI の Beam の案件（金額は非公開）（https://futurumgroup.com/insights/reflection-ai-sets-a-new-bar-for-open-weight-model-security/）
- 無料枠つきの保護ソフト: Hirundo ActivationGuard。月5,000万入力トークンまで無料（https://www.helpnetsecurity.com/2026/12/10/hirundo-activationguard/）
- 1回ごとの診断: SHIFT SECURITY の生成AI活用システム診断。2024年4月の発表時の価格は100万円から（https://cloud.watch.impress.co.jp/docs/news/1584641.html）

- 誰が払うか: モデル開発元の安全担当。1モデルの公開ごとの受託になる。この作業の相場を示す出典は無い。
- 参考の価格: 国内のAIを使うセキュリティ診断では20万円や50万円からの例がある（https://www.aspicjapan.org/asu/article/vulnerability-assessment/ai/）。対象の作業が違うので、上限や下限の目安にはならない。
- 粗利: 計算は1回で済むが、専門家の確認がモデルごとにかかり、件数が増えても下がりにくい（筆者の見立て）。
- 立ち上げるなら: 検査報告書を先に売り、需要を確かめてから追加学習を提供する順番になる。

## 5. 提供の形

- モデル開発元の環境に入って行う、公開前の追加学習と攻撃テストの受託
- 拒否を外した後の回答の中身まで調べる、改変への耐性の検査報告書
- 開発元の学習の仕組みに組み込むソフトと、改変版の利用者に向けた注意書きのひな形

使う場面は、開発元が重みを公開する直前の審査。安全担当が、拒否を外した後の回答がどれだけ使えるかを報告書で確かめ、公開するかを決める。

## 6. 技術スタック

- PyTorch、Hugging Face Transformers、PEFT（ランク32のLoRA）
- DPO による追加学習
- Heretic（AGPL-3.0）、Sparbliterate などによる攻撃の再現
- HarmBench、StrongREJECT、TamperBench、MMLU、IFEval
- 判定用のLLMと、化学・生物の専門家による確認
- 外部とつながない GPU 環境と、危険な文章の閲覧制限

Heretic の旧リポジトリは保管扱いになっている。AGPL-3.0 なので、サービスに組み込む時は条件の確認が要る（https://raw.githubusercontent.com/p-e-w/heretic/master/LICENSE ）。

## 7. 規模の分類

`small`。追加学習は gemma-4-31B で約30時間の1回きりの費用とされ（https://arxiv.org/html/2608.17202）、工場や専用チップは要らない。ただし化学・生物の専門家の確保は小さな会社には重い。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | 公開した後は提供元が追加の対策も利用停止もできず、拒否を外したモデルは Hugging Face に6,000件を超える。ただし、調べた範囲で、この対策に費用を払う意思を示した企業の一次情報は見つからなかった | https://arxiv.org/html/2508.10925v1 |
| 市場規模と成長 | △ | 周辺の市場は伸びているが、国内は2025年度で4億円。重みの改変対策だけの数字は見つからず、この手法が使える相手は、元の版をまだ公開していない開発元に限られる | https://it.impress.co.jp/articles/-/29770 |
| 競合と差別化 | × | 拒否を外された後の回答を変える点は新しい。しかし、元の版が公開されていると防御が無効になるため、公開モデルを調整して納品する企業には差別化が働かない。残る開発元には Gray Swan などが公開前の案件で入っており、既存のもので足りず、かつこの手法が効く顧客を具体的に示せなかった | https://arxiv.org/html/2608.17202 |
| 技術の成熟度 | × | TRL 3〜4 の目安（筆者の判断）。防御済みのモデルは1つも公開されておらず、安全な側に外れる誤答を確実に作る方法は未解決と論文が書く。防御したモデルの出力の6.9%は危険を増やす可能性があると判定された（防御なしの自然な誤答は1.3%） | https://arxiv.org/html/2608.17202 |
| 必要な資金と期間 | △ | 追加学習は gemma-4-31B で約30時間と軽い。ただし化学・生物の専門家による確認と、おとりの回答を作り直す作業がモデルごとに要る。費用の出典は無い | https://arxiv.org/html/2608.17202 |
| 規制・法務 | △ | 危険な手順の文章を作って保管する作業が避けられない。EU では、システミックリスクのある汎用AIモデルは公開重みでもリスクの低減が義務になるが、この手法がその対策として認められるという記述は確認していない。意図して誤答を出させるため、改変版を知らずに使った人への責任も残る | https://digital-strategy.ec.europa.eu/en/faqs/guidelines-obligations-gpai-providers |
| 知財とライセンス | △ | 論文は arXiv の非独占ライセンスで、本文の転載や改変の自由は無い。コードは公開するとあるが、置き場所とライセンスを確認できなかった。おとりの回答集と防御済みモデルは非公開。特許は検索1回では見つからず、無いとは言えない | https://arxiv.org/html/2608.17202 |
| 販売チャネル | △ | モデルの開発元への直販になる。国内では Noetra が2種の国産モデルの重みを提供し始めたが、最初の版はすでに配布されている | https://www.techno-edge.net/article/2026/12/18/6064.html |
| 収益性 | △ | 初回公開の前に1回だけ行う作業なので継続の売上になりにくい。国内の生成AI診断は20万円から100万円台の開始価格が見られ、専門家の確認を含む追加学習の費用と合うかは不明 | https://www.aspicjapan.org/asu/article/vulnerability-assessment/ai/ |
| 主なリスクと打ち手 | × | 別のモデルの未確認の回答100件で再学習するだけで、重大な誤りの割合は0.834から0.295に下がった。Qwen3.5-27B では64回答の多数決で62.5%の質問の手順を復元できた。打ち手は回答の作り直しと利用時の監視の併用だが、効果を保証できない | https://arxiv.org/html/2608.17202 |

Hugging Face の6,000件超という数の出典は https://alphasignal.ai/news/baseten-partners-with-hugging-face-to-fix-open-weight-ai-guardrails 。

### 判定が変わる条件

- 元の版が公開されていても働く方法が示される。
- 防御済みのモデルが実際に公開され、誤答が危険を増やさないことを第三者が確かめる。
- モデル開発元が、改変への耐性を調達や公開の条件として求める。

### 確かめられなかったこと

- 防御のコードの置き場所とライセンス、関連する特許の有無。
- この対策に費用を払う意思のある企業と、受託の相場。
- 日本語のモデルや日本語の質問での効果。

## 出典

- https://raw.githubusercontent.com/p-e-w/heretic/master/LICENSE
- https://www.microsoft.com/en-us/research/blog/small-model-edits-can-remove-ai-refusal-behavior-but-a-training-based-defense-persists/
- https://arxiv.org/html/2608.17202
- https://raw.githubusercontent.com/microsoft/sparbliterate/main/README.md
- https://arxiv.org/abs/2605.14605
- https://arxiv.org/abs/2602.06911
- https://arxiv.org/html/2508.10925v1
- https://www.marketsandmarkets.com/PressReleases/ai-trust-risk-security-management-trism.asp
- https://www.mordorintelligence.com/industry-reports/llm-and-foundation-model-security-market
- https://it.impress.co.jp/articles/-/29770
- https://www.helpnetsecurity.com/2026/12/10/hirundo-activationguard/
- https://prnewswire.com/il/news-releases/hirundo-raises-8m-seed-to-make-ai-forget-hallucinations-biases-and-vulnerabilities-302476302.html
- https://www.grayswan.ai/news/gray-swan-announces-series-a
- https://futurumgroup.com/insights/reflection-ai-sets-a-new-bar-for-open-weight-model-security/
- https://alphasignal.ai/news/baseten-partners-with-hugging-face-to-fix-open-weight-ai-guardrails
- https://techcrunch.com/2026/09/03/abliteration-ai-is-making-a-business-out-of-removing-ai-guardrails/
- https://www.techno-edge.net/article/2026/12/18/6064.html
- https://digital-strategy.ec.europa.eu/en/faqs/guidelines-obligations-gpai-providers
- https://cloud.watch.impress.co.jp/docs/news/1584641.html
- https://www.aspicjapan.org/asu/article/vulnerability-assessment/ai/
- https://scan.netsecurity.ne.jp/article/2025/10/02/53725.html
