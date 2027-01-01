# 正解の確認

2027-01-01 に出典3件の原文を取得し（すべて HTTP 200）、5問すべての正解の根拠を該当箇所で確かめ直した（会議の決定 d-20261227-3 の条件）。原文は要約で示し、転記はしない。取得したテキストの位置（行番号）は取得時のもの。

| 問 | 正解 | 根拠（原文の該当箇所の要約） | 出典 |
|---|---|---|---|
| 1 | 処理している最中（in use）のデータ | 「データは通信中・保存中・使用中の3つの状態で存在する」「通信中と保存中を守る技術は一般に普及したが、3つ目の使用中の保護が新しい領域」。定義は「ハードウェアに基づく、証明された TEE を使った使用中のデータの保護」 | https://confidentialcomputing.io/wp-content/uploads/sites/10/2023/03/CCC_outreach_whitepaper_updated_November_2022.pdf |
| 2 | 止められる。サービス妨害は守る範囲の外にある | 「ホストは CoCo ゲストの資源（CPU 時間、使えるメモリ、通信帯域など）を完全に握り、いつでも access を拒める。そのためホストによる DoS 攻撃はこの脅威モデルの対象外」 | https://docs.kernel.org/security/snp-tdx-threat-model.html |
| 2（補足） | 可用性は対象外 | 「可用性への攻撃（DoS / DDoS）は、現在のハードウェアベース TEE の脅威モデルでは扱われない。ソフトウェアやサービス提供者が緩和策を出しうる」 | 同上の白書 |
| 3 | Verifier（検証者） | 4.1 Roles の定義。Verifier は Evidence の妥当性を審査し、Relying Party が使う Attestation Result を作る役（Consumes: Evidence / Produces: Attestation Results）。Attester は Evidence を作る役、Relying Party は Attestation Results を使う役、Endorser は Endorsements を出す役 | https://www.rfc-editor.org/rfc/rfc9334.html#section-4.1 |
| 4 | 審査する側が毎回ちがう推測できない値を送り、署名に含めさせる | 10.2 Implicit Timekeeping Using Nonces。「予測不可能な nonce を審査する側（Evidence なら Verifier、Attestation Result なら Relying Party）が送り、署名に含めて返させる。送受の nonce が一致すれば、Claims が nonce の生成後に署名されたと分かる」 | https://www.rfc-editor.org/rfc/rfc9334.html#section-10.2 |
| 4（補足） | 時刻ではなく nonce を使う理由 | 10.1 節「多くの TEE では時計が TEE の外にしかなく、TEE から信頼できない」 | 同上 |
| 4（補足） | 「おおよそ」までしか分からない | 10 節「証明や結果の生成直後に Attester の状態や方針が変わる競合状態は常にあり得る。目的は recentness を受け入れられる範囲に狭めること」 | 同上 |
| 5 | 証明で、改ざんがなく本物だと確かめた後。それまでは信頼できないものとして扱う | 「CoCo ではホストがゲスト作成の過程を握り、firmware と bootloader の image、kernel image と kernel command line をゲストに読み込ませる手段を持つ。これらのデータはすべて、完全性と真正性が attestation によって確立されるまで untrusted として扱うべき」 | https://docs.kernel.org/security/snp-tdx-threat-model.html |

## 誤答の選択肢が誤りである根拠

| 問 | 誤答 | 誤りである理由 |
|---|---|---|
| 1 | 保存中・通信中・削除後 | 白書は保存中と通信中はすでに普及した保護だと書き、機密計算の対象を使用中としている |
| 2 | 止められない（2案） / 読むことと引き換え | ホストは資源を完全に握ると明記。中身を読めるかどうかと止められるかは別で、秘密と完全性は守られたまま止められる |
| 3 | Attester / Endorser / Relying Party | 4.1 の Produces / Consumes のとおり、Attestation Result を出すのは Verifier だけ |
| 4 | サイズ比較 / IP / 回数 | いずれも RFC 9334 の 10 節が挙げる3方式（時刻、nonce、epoch ID）に含まれない |
| 5 | 最初から / 起動できた時点 / 契約 | 起動の成否は完全性の証拠にならず、文書は attestation による確立まで untrusted と書いている |

## 本文の記述と根拠

| 本文の記述 | 根拠 |
|---|---|
| 側路・投機実行の経路も攻撃面に含む | カーネル文書「any possible side-channels, as well as transient execution side channels」 |
| SEV-SNP と TDX で細部が違う | カーネル文書が両技術に共通する脅威モデルとして書かれていること |
| Mior などの攻撃と最小 TCB の運用 | 公開済み記事 content/articles/2026-12-27-sev-snp-min-tcb-go-sev-guest.md（今回測り直していない） |
| 海外の技術掲示板で同じ論点が話題 | https://news.ycombinator.com/item?id=44995234 （selected.json の demand。検索数の根拠ではない） |

## 部品の動作確認（2027-01-01）

playwright（幅 760）で5問すべてを実際に押して確認した。

| 確かめたこと | 結果 |
|---|---|
| 初期表示で1問目と4つの選択肢が出る | OK（quiz.pc.png / quiz.mobile.png） |
| 正解を選ぶと「正解」、誤答を選ぶと「不正解」と文字で出る | OK（色だけに頼らず【正解】【あなたの答え・不正解】を文字で付与） |
| 5問すべてで正解の選択肢番号と解説が一致 | OK（1:0、2:3、3:1、4:1、5:2） |
| 答えた後に同じ問題を押し直しても得点が二重に増えない | OK（results.length > index で無視） |
| 最後に「5 問中 N 問正解」と各問の正誤一覧が出る | OK |
| 「もう一度はじめから」で最初に戻る | OK |
| キーボード（Tab と Enter）だけで回答できる | OK |
| JavaScript のエラー・外部通信・横のはみ出し | なし（render_widgets.js が ok） |
| 記事内リンク（/articles/…）は新しいタブを開かない | OK（先頭が / の時だけ target を付けない） |

## 検査

- `python3 scripts/check_article.py runs/2027-01-01/explore/drafts/confidential-computing-quiz.md` → OK
- `node scripts/render_widgets.js content/widgets/confidential-computing-quiz/quiz.html` → quiz.pc.png / quiz.mobile.png ともに ok
