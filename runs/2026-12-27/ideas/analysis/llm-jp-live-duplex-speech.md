# LLM-jp-Live（日本語の同時双方向音声対話モデル）の事業化検証

判定: **no-go** / 規模: small

日本語の全二重対話をApache 2.0で公開した研究の価値は高い。しかし公開元が試作段階とし、固有名詞と数字の聞き取りが特に苦手で、雑音環境も十分に確かめておらず、有力な用途の電話応対に必要な性能が示されていない。閉域提供はVerbex、業務指示つきの全二重はNTT、人物設定できる公開モデルはHaruがあり、このモデルを選ぶ顧客と理由を出典で確かめられなかったため no-go とする。

想定した主な用途は、自治体や金融機関の閉域環境で動く電話の一次受け。代替案として、電話応対の研修相手と開発者向けの受託も見た。

## 1. 研究の中身

国立情報学研究所が2026年12月25日に公開した。LLM-jp-4 8B Instructの重みを固定し、LoRAと音声の入出力部分を学習して、聞きながら話す対話を1つのモデルで行う（https://www.nii.ac.jp/news/release/2026/1225-2.html）。ユーザの音声を80ミリ秒ごとに聞き、同時に文字と音声を出す（https://huggingface.co/llm-jp/llm-jp-live-v1）。

公開元の評価（https://github.com/llm-jp/llm-jp-live-v1/blob/main/EVALUATION.md）で示された主な値は次のとおり。

- 一対比較の勝率は、Haru 4Bに68%（19/28）、LLM-jp-Moshi v1.1-baseに70%（19/27）、Haru 122Bに39%（11/28）。Haru 122Bとの差は有意ではないが、約30票と少なく、同等と示されたわけではない。
- 音声の品質の評点は2.93で、Haru 122Bの3.53とHaru 4Bの3.41より低い。
- 短い文章を音声で聞いて答えるJaQuADの正答率は0.57（74問）。比べた中では最も高いが、4割強は誤答になる。
- 話者交替で話し始めた割合は0.50で、人間の0.77より低い。
- 相づちだけを打つ場面で自分の番として話し始めた割合は0.35（人間は0.13、参考値）。

公開元が挙げる制限は重い（https://huggingface.co/llm-jp/llm-jp-live-v1）。固有名詞と数字の聞き取りが特に苦手で、話し終えても答え始めないことがある。声は選べない。雑音、エコー、複数人の声がある環境の性能は十分に確かめていない。

**ライセンス**: 重みはApache 2.0で商用利用できる。Moshiを初期値とする部分があり、CC BY 4.0の表示が要る（https://huggingface.co/llm-jp/llm-jp-live-v1）。学習に使ったReazonSpeechは、著作権法30条の4の情報解析に利用目的を限っている（https://research.reazon.jp/projects/ReazonSpeech/）。関連特許の有無は調べていない。

### 評価実験の中身

**人による一対比較（Spoken Dialogue Arena）**（用途との一致: different）

- 問題: 評価者が名前を伏せた2つのモデルと順にブラウザで1〜2分ずつ声で会話し、4項目の5段階評点と、どちらが良かったかの投票を答える。話題は自由（例を5つ表示）。
- 比べた条件: 会話の相手となるモデルそのもの。LLM-jp-Live-v1と、Haru 122B、Haru 4B、LLM-jp-Moshi v1.1-base、J-Moshi-ext、LLM-jp-Moshi v1の5つを1つずつ組にした（各30〜34票、計161票）。Haruには公開元の公式の人物設定を渡した。モデルごとに規模・学習データ・構成がまとめて違い、1つの要素だけを変えた比較ではない。
- 原文: 「話題は自由で，話題の例を 5 つ画面に出しています．」（https://github.com/llm-jp/llm-jp-live-v1/blob/main/EVALUATION.md）
- 用途との違い: 用途は決まった手順で用件を聞き取り完了させる電話応対だが、評価は自由な雑談の好みであり、用件の完了率も正確さも測っていない。

**割り込みの評価（200件）**（用途との一致: partial）

- 問題: モデルが話している途中に、ユーザ役の合成音声で口をはさみ、発話が止まるまでの時間、次に話し始めるまでの時間、返事が割り込みに合っているか（0〜5点、Gemma 4 31Bが採点）を測る。
- 比べた条件: 同じ種類の割り込み音声を渡すモデルを変えた。LLM-jp-Live-v1、LLM-jp-Moshi v1.1-base、J-Moshi-ext、LLM-jp-Moshi v1の4つ。条件に合わない件を除くため、測れた件数は95〜200件とモデルごとに違う。Haruと商用APIは比べていない。
- 原文: 「モデルが話している途中でユーザが口をはさんだとき，どれくらい速く反応し，割り込みの内容に合った返事ができるか」（https://github.com/llm-jp/llm-jp-live-v1/blob/main/EVALUATION.md）
- 用途との違い: 言い直しへの対応は電話応対でも起きるが、評価は合成音声とモデル単体の計算時間によるもので、電話回線の音質、雑音、通信の遅れ、業務手順、相づちで止まらないことは測っていない。

どちらもモデルを丸ごと入れ替えた比較であり、日本語LLMを起点にしたことや強化学習だけの効果を切り分けたものではない。このほか、GPT-Realtime-2など商用APIとの比較は公開元の評価に含まれない。

## 2. 市場

- 2024年度90億円、2029年度313億円の予測（2023〜2029年度の年平均成長率31.7%）。範囲: 国内。コールセンターサービス事業者が提供するAIサービス（テキストと音声、運用業務を含む。事業者売上高ベース）（https://www.yano.co.jp/press-release/show/press_id/4096）
- 2025年82.3億ドル、2026年103.4億ドル、2030年254.7億ドルの予測。範囲: 世界のボイスボット市場（スマートスピーカーなど幅広い需要を含む）（https://www.gii.co.jp/report/tbrc2014243-voicebot-global-market-report.html）
- 生成AIを何らかの業務で利用している割合86.4%（2025年度調査）。範囲: 日本企業への調査。市場規模ではなく普及の指標（https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121130.html）

2つの市場規模は範囲が違うため、直接は比べられない。矢野経済研究所は、普及の課題として生成AIの誤答のリスクを挙げている（https://www.yano.co.jp/press-release/show/press_id/4096）。

この研究がそのまま取れる市場は、音声を外部クラウドに出せず、短い案内で済み、名前や番号の聞き取りが要らない日本語の窓口に絞られる。この範囲の市場規模は見つからなかった。

## 3. 競合と実装例

- **Verbex**: オンプレミス、閉域接続、ガバメントクラウド想定の構成に2026年6月に対応を発表。LLM-jp-Liveを使うと1モデルで全二重にできる点が違うが、業務接続と運用では劣る（https://prtimes.jp/main/html/rd/p/000000012.000172103.html）
- **NTT（Full-duplex型音声対話AI）**: 2026年10月発表。全二重に加え、指示文による業務手順の指定と外部システムの参照・更新ができる。コールセンターでの共同実験を計画中の段階。LLM-jp-Liveの違いは重みが公開され誰でも改変できること（https://digitalpr.jp/r/146677）
- **higurashi（Haru-4B / Haru-122B-A10B-Preview）**: 同じApache 2.0の全二重モデル。人物設定と声を指定できる。LLM-jp-Liveは日本語の質問応答の点が高いが、声は選べず、一対比較では122B版に39%（11/28、有意差なし）（https://huggingface.co/higurashi-ai/Haru-4B）
- **Recho**: 金融などに導入例のある音声AI。調達総額は約7億円規模（2026年3月報道）。LLM-jp-Liveの違いは自社で持てる公開モデルであること（https://thebridge.jp/2026/03/recho-raises-series-a-funding-for-ai-voice-platform）
- **OpenAI GPT-Realtime-2**: クラウドのAPI。音声は100万トークンあたり入力32ドル、出力64ドル。相づちを割り込みと扱う不満があるが（https://community.openai.com/t/realtime-api-interrupts-too-aggressively-on-filler-words-hmm-ok-etc/1378522）、LLM-jp-Liveがこれを解決するという直接の比較はない（https://developers.openai.com/ja-JP/api/docs/models/gpt-realtime-2）
- **exaBaseロープレ**: 研修用途の代替案での競合。人物像と場面をテキストで設定できる。利用料2,000〜3,000円/時間、初期費用300万円（掲載サイトの記載）。LLM-jp-Liveは公開実装に人物設定の口が見当たらない（https://www.aspicjapan.org/asu/article/58003）
- **DeepAI 対話AIロープレ**: 声で応対する研修サービス。国内クラウドで管理し、大手コールセンターに導入済みと説明。同上の理由で差を示せなかった（https://crystal-method.com/blog/ai-roleplay-call-center/）

このモデルの違いは、日本語の質問応答の点が高い全二重モデルを自社で持ち、改変できること。ただし「誰が、なぜ既存のものでは足りないのか」は確かめられなかった。閉域を求める組織には既に提供元があり、相づちで止まる不満を持つ開発者には、意味で発話の終わりを判定する別の音声認識で解決したという報告もある（https://community.openai.com/t/realtime-api-interrupts-too-aggressively-on-filler-words-hmm-ok-etc/1378522）。

研修の用途では、顧客役の人物像を指定できることが要る。公開実装のサーバの起動オプションには人物設定が見当たらず（https://github.com/llm-jp/llm-jp-live-v1/blob/main/llmjp_live/server.py）、Haruや既存の研修サービスのほうが合う。

## 4. ビジネスモデル

- **時間課金＋初期費用**: exaBaseロープレ: 利用料2,000〜3,000円/時間、初期費用300万円（https://www.aspicjapan.org/asu/article/58003）
- **APIの従量課金**: OpenAI GPT-Realtime-2: 音声100万トークンあたり入力32ドル、出力64ドル（https://developers.openai.com/ja-JP/api/docs/models/gpt-realtime-2）
- **閉域環境への導入と運用支援**: Verbex: 顧客ごとに構成を設計して提供（価格は発表文に見当たらない）（https://prtimes.jp/main/html/rd/p/000000012.000172103.html）

作る場合の案は、導入先の組織が初期構築費と月額の運用費を払う形。最初は受託で1業務に絞り、共通部分を製品にする順番になる。粗利はGPU 1台で扱える同時通話数で決まるが、公開サーバは同時に1人で（https://github.com/llm-jp/llm-jp-live-v1）、多重化した時の原価は示せない。

## 5. 提供の形

- 閉域ネットワーク内のサーバに置く電話一次受け（自治体の代表電話、金融の問い合わせ窓口）。PBXとつなぎ、難しい用件は職員へ転送する
- 社内のWebアプリで行う電話応対の練習相手（コールセンターの新人研修）。ヘッドホンで話し、記録を管理者が見る
- 音声対話を組み込む開発者向けの、導入・追加学習・評価の受託

## 6. 技術スタック

- LLM-jp-Live-v1（LLM-jp-4-8B-Instruct＋LoRA、Whisper large-v3エンコーダ、Moshi由来のDepth Transformer、Mimi）
- メモリ24GB以上のNVIDIA GPU、Linux、Python 3.12
- WebSocketの音声サーバとSIP/PBXゲートウェイ（追加開発）
- 業務手順の制御、外部参照、復唱確認、人への転送（追加開発）
- Full-Duplex-Bench-JAと実際の電話音声による評価

動作環境の出典は https://github.com/llm-jp/llm-jp-live-v1 。

## 7. 規模の分類

`small`。重みと推論コードが公開され、24GBのGPU 1台で動くため、試作は少人数でできる（https://github.com/llm-jp/llm-jp-live-v1）。電話の本番運用まで進めると、追加学習と接続開発で費用は増える。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | ○ | コールセンター部門で生成AI活用サービスを導入済みが19.0%、導入予定が30.0%。人手不足による自動化の需要が続くとされる。閉域で使いたい組織があることも、提供側の発表にある（https://prtimes.jp/main/html/rd/p/000000012.000172103.html） | https://www.yano.co.jp/press-release/show/press_id/4096 |
| 市場規模と成長 | ○ | 国内のコールセンターサービス事業者が提供するAIサービスは2024年度90億円、2029年度313億円の予測。ただし閉域・全二重だけの市場規模は見つからなかった | https://www.yano.co.jp/press-release/show/press_id/4096 |
| 競合と差別化 | × | 閉域の日本語音声対話はVerbexが提供し、全二重と業務指示・外部参照の両立はNTTが開発済み、公開モデルで人物設定と声を選べるものはHaruがある。このモデルならではの理由で選ぶ顧客を、出典つきで示せなかった。既存のものがあること自体を理由にした×ではない | https://digitalpr.jp/r/146677 |
| 技術の成熟度 | × | 公開元が試作段階と明記（TRL 4前後と筆者が推定）。固有名詞と数字の聞き取りが特に苦手、話し終えても答え始めないことがある、雑音・エコー環境の性能は十分に確かめていない。電話応対の中心作業に直接かかわる弱点 | https://huggingface.co/llm-jp/llm-jp-live-v1 |
| 必要な資金と期間 | △ | 24GB以上のGPU 1台で試作はできるが、公開サーバは同時に1人。多回線化、業務手順、外部参照の追加学習が要り、金額と期間の根拠は得られなかった | https://github.com/llm-jp/llm-jp-live-v1 |
| 規制・法務 | △ | 通話には個人情報が含まれ、利用目的の範囲内かの確認が要る。自社環境で動かせば外部への提供は減らせるが、義務は残る | https://www8.cao.go.jp/cstp/ai/ai_senryaku/3kai/kojinjouhou.pdf |
| 知財とライセンス | △ | 重みとコードはApache 2.0。Moshi由来の部分はCC BY 4.0の表示が必要。学習に使ったReazonSpeechは著作権法30条の4の情報解析に目的を限るため、自社で追加学習に使う時は別に確認が要る | https://huggingface.co/llm-jp/llm-jp-live-v1 |
| 販売チャネル | △ | 金融・自治体はPBX・CTIとの接続と既存ベンダーとの関係が前提。Rechoは日本郵政キャピタルやKDDI系ファンドから出資を受け、銀行の導入例を持つ。新規参入者は代理店か構築会社との協業が要る | https://thebridge.jp/2026/03/recho-raises-series-a-funding-for-ai-voice-platform |
| 収益性 | △ | 公開実装は1台のGPUで同時1通話のため、回線数に比例してGPU費が増える。多重化した時の原価は出典がなく、粗利を示せない | https://github.com/llm-jp/llm-jp-live-v1 |
| 主なリスクと打ち手 | △ | 誤答、聞き間違い、無応答が主なリスク。打ち手は人への転送と復唱確認だが、公開実装に業務指示や外部参照の口は見当たらず、追加開発が前提になる | https://github.com/llm-jp/llm-jp-live-v1/blob/main/llmjp_live/server.py |

× が2つあるため no-go。

**見直す条件**

- 実際の電話音声で、名前・番号の聞き取りと用件の完了率が示される。
- 業務の指示文や外部参照に対応した版が出る。
- 1台のGPUで多くの通話を同時に扱える実装が出る。
- 既存の閉域サービスでは足りないという顧客の声が、出典つきで見つかる。

**確かめられなかったこと**

- 閉域・全二重に絞った市場規模、Verbexの価格、多重化した時のGPU原価。
- 研究会の発表論文は開いていない。数値は公開モデルで測り直した公開元の評価を使った。
- LLM-jp-Zoom1の利用条件（配布ページの閲覧に認証が必要だった）。

## 出典

- https://www.nii.ac.jp/news/release/2026/1225-2.html
- https://huggingface.co/llm-jp/llm-jp-live-v1
- https://github.com/llm-jp/llm-jp-live-v1
- https://github.com/llm-jp/llm-jp-live-v1/blob/main/EVALUATION.md
- https://github.com/llm-jp/llm-jp-live-v1/blob/main/llmjp_live/server.py
- https://llm-jp.github.io/llm-jp-live-v1/
- https://digitalpr.jp/r/146677
- https://businessnetwork.jp/article/38059
- https://prtimes.jp/main/html/rd/p/000000012.000172103.html
- https://huggingface.co/higurashi-ai/Haru-4B
- https://huggingface.co/higurashi-ai/Haru-122B-A10B-Preview
- https://thebridge.jp/2026/03/recho-raises-series-a-funding-for-ai-voice-platform
- https://www.yano.co.jp/press-release/show/press_id/4096
- https://it.impress.co.jp/articles/-/29401
- https://www.gii.co.jp/report/tbrc2014243-voicebot-global-market-report.html
- https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121130.html
- https://www.aspicjapan.org/asu/article/58003
- https://crystal-method.com/blog/ai-roleplay-call-center/
- https://developers.openai.com/ja-JP/api/docs/models/gpt-realtime-2
- https://community.openai.com/t/realtime-api-interrupts-too-aggressively-on-filler-words-hmm-ok-etc/1378522
- https://research.reazon.jp/projects/ReazonSpeech/
- https://www8.cao.go.jp/cstp/ai/ai_senryaku/3kai/kojinjouhou.pdf
