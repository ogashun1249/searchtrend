---
type: explore
series: quiz
title: Confidential Computingを5問で確かめる クラウドに中身を見せない計算
slug: confidential-computing-quiz
date: 2027-01-01
description: 機密計算（Confidential Computing）は何を守り、何は守らないのか。証明は誰が確かめるのか。標準とLinuxカーネルの文書を根拠にした4択5問のクイズで、3分で確かめられます。
keyword: Confidential Computing
tags: [confidential computing, tee, attestation, セキュリティ, クイズ]
sources:
  - https://confidentialcomputing.io/wp-content/uploads/sites/10/2023/03/CCC_outreach_whitepaper_updated_November_2022.pdf
  - https://docs.kernel.org/security/snp-tdx-threat-model.html
  - https://www.rfc-editor.org/rfc/rfc9334.html
---

![Confidential Computing の守る範囲と証明のしくみを4択5問で確かめるクイズ](widget:quiz)

ここから下には答えが書いてあります。先に上の5問をどうぞ。

## そもそも何をする技術か

自分のデータをよそのサーバーで処理してもらうとき、困ることがあります。ディスクに置いたデータは暗号化できます。ネットワークを流れるデータも暗号化できます。でも、計算する瞬間のデータは、メモリの上に素のまま置かれます。サーバーを管理している人や、管理者の権限を盗んだ誰かのように、そこを覗ける立場の人からは、守りようがありませんでした。

Confidential Computing（機密計算）は、この「処理している最中」を、CPU のハードウェアで作った保護された区画の中で計算することで守ります。この区画を {{TEE|Trusted Execution Environment。CPU が作る保護された実行区画。外からは中のメモリを読めない}} と呼びます。Confidential Computing Consortium の白書は、これを「ハードウェアに基づく、証明された TEE を使った、使用中のデータの保護」と定義しています。

注意したいのは、これが魔法の箱ではないことです。守る範囲がはっきり決まっていて、範囲の外に置かれているものがあります。そして区画が本物かどうかは、確かめるまで分かりません。クイズの2問目以降は、そこを問うています。

## 答えと解説

### 1問目 新しく守るのはどの状態のデータ？

正解は「処理している最中（in use）のデータ」です。

白書は、データには通信中（in transit）・保存中（at rest）・使用中（in use）の3つの状態があると整理しています。前の2つを守る方法はすでに広く使われていて、3つ目が新しい領域（the new frontier）だ、というのが出発点です。

### 2問目 クラウド側は機密 VM を止められる？

正解は「止められる。サービス妨害は守る範囲の外にある」です。

Linux カーネルの脅威モデル文書は、ホストが機密 VM の資源（CPU 時間、使えるメモリ量、通信帯域など）を完全に握っていて、いつでもアクセスを拒めると書いています。そのため、ホストによる {{DoS|Denial of Service。サービス妨害。処理を止めたり遅らせたりして使えなくする攻撃}} はこの脅威モデルの対象外だ、と明記されています。

白書の側も同じことを別の言い方で書いています。可用性への攻撃（DoS や DDoS）は、今のハードウェアベースの TEE の脅威モデルでは扱われておらず、ソフトウェアやサービス提供者が別途対策するもの、という位置づけです。

つまり守られるのは、中身の秘密（confidentiality）と、書き換えられないこと（integrity）です。動き続けること（availability）は別の問題として残ります。クラウド事業者を信頼しなくてよくなるわけではなく、「データを読まれないために信頼しなくてよくなる」だけだ、と読むほうが正確です。

### 3問目 証明を審査するのは誰？

正解は「Verifier（検証者）」です。

証明（attestation）のやりとりに出てくる役を、RFC 9334 という標準が整理しています。

| 役 | すること |
|---|---|
| Attester | 自分の状態について Evidence（証拠）を作る |
| Verifier | Evidence を審査し、Attestation Result（証明結果）を出す |
| Relying Party | Attestation Result を受け取り、実際の行動を決める |
| Endorser | Attester の能力を保証する情報を出す（多くは製造元） |

表は RFC 9334 の 4.1 節の定義をもとに、主なものだけを抜き出して短くまとめたものです。

この分け方が役に立つのは、「誰を信じているのか」が見えるからです。たとえばクラウド上の機密 VM に秘密鍵を渡すとき、鍵を持っている自分のサーバーが Relying Party、証明書の連鎖や参照値を見て合否を出す仕組みが Verifier にあたります。Verifier を誰が動かすかで、信頼する相手が変わります。海外の技術掲示板でも、間に別のものを挟まれていないとどう信じられるのか、証明を自分の信じる機器で検証するのか、という形で同じ論点が話題になっています（[Hacker News の議論](https://news.ycombinator.com/item?id=44995234)）。

### 4問目 古い証明の使い回しをどう見破る？

正解は「審査する側が毎回ちがう推測できない値を送り、署名に含めさせる」です。

この値を {{nonce|number used once。一度だけ使う値。推測できない値を毎回作って送る}} と呼びます。RFC 9334 の 10.2 節は、審査する側（Evidence なら Verifier、Attestation Result なら Relying Party）が予測不可能な nonce を送り、相手がそれを署名に含めて返す方式を挙げています。送った nonce と返ってきた nonce が一致すれば、その署名は nonce を作った後に行われたと分かります。

時刻を付ければいいのでは、と思うかもしれません。RFC はその方法（10.1 節）も挙げていますが、今の TEE の多くでは信頼できる時計が TEE の外にしかなく、TEE から信用できない、と書いています。だから時刻の代わりに nonce を使います。

ただし RFC 自身が限界も書いています。分かるのはおおよその時期であり、証明を作った直後に状態が変わる競合状態はいつでもあり得る、という点です。証明は「この瞬間までは大丈夫だった」を示すもので、以後ずっとを保証するものではありません。

### 5問目 ホストが渡す起動用のデータはいつから信じてよい？

正解は「証明で、改ざんがなく本物だと確かめた後。それまでは信頼できないものとして扱う」です。

Linux カーネルの脅威モデル文書は、機密 VM を作る過程を普通はホストが握っていて、ファームウェアとブートローダーの実体、カーネルの実体、カーネルの起動オプションを VM に読み込ませる手段を持っていると述べています。そのうえで、これらのデータはすべて、完全性と真正性が証明によって確立されるまでは信頼できないものとして扱うべきだ、と書いています。

ここが、この技術のいちばん誤解されやすい所かもしれません。機密 VM を起動できたことは、中身が正しいことの証拠になりません。改ざんされたカーネルも起動します。起動したものが意図したものかどうかは、証明結果を受け取って自分で照合して初めて分かります。

## 前提と限界

この5問は、技術のごく入口だけを扱っています。扱っていないことを挙げておきます。

- 実装ごとの違い。AMD SEV-SNP と Intel TDX では、証明の形も守る範囲の細部も違います。カーネルの文書は両者に共通する部分をまとめたものです。
- 物理的な攻撃や {{サイドチャネル|処理時間や消費電力など、計算の副作用から中身を推測する攻撃}}。カーネルの文書は、サイドチャネルや投機実行の経路も攻撃面に含むと書いています。実際に SEV-SNP への攻撃も報告されていて、最小 TCB の値をどう決めるかという運用の話につながります（[SEV-SNP の最小 TCB をどの値にするか](/articles/sev-snp-min-tcb-go-sev-guest)）。
- 証明結果の見方。参照値をどこから持ってきて何と比べるかは、実装と運用の設計そのものです。

出典はいずれも 2027-01-01 に原文を取得して該当箇所を確認しました。日本語の訳と要約はこちらで付けたもので、原文の表現そのままではありません。

## まとめ

機密計算は、処理している最中のデータを CPU の保護区画で守る技術です。守るのは中身の秘密と完全性で、止められないこと（可用性）は守る範囲の外にあります。そして保護区画が本物かどうかは、証明を受け取って審査するまで分かりません。ホストが読み込ませる起動用のプログラムは、確かめるまで信頼できないものとして扱う、というのがカーネルの文書の立場です。「ハードウェアで守られているから安心」ではなく、「何を確かめたか」で語れるようになると、この技術の話は通じやすくなります。

## 参考リンク

- [Confidential Computing Consortium: Confidential Computing - Hardware-Based Trusted Execution for Applications and Data（2022年11月更新の白書、PDF）](https://confidentialcomputing.io/wp-content/uploads/sites/10/2023/03/CCC_outreach_whitepaper_updated_November_2022.pdf)
- [Linux kernel documentation: Confidential Computing threat model for x86 virtualization](https://docs.kernel.org/security/snp-tdx-threat-model.html)
- [RFC 9334: Remote ATtestation procedureS (RATS) Architecture](https://www.rfc-editor.org/rfc/rfc9334.html)
- [RFC 9334 4.1 Roles（役の定義）](https://www.rfc-editor.org/rfc/rfc9334.html#section-4.1)
- [RFC 9334 10.2 Implicit Timekeeping Using Nonces（nonce による鮮度の確認）](https://www.rfc-editor.org/rfc/rfc9334.html#section-10.2)
- [Hacker News: Rethinking the Linux cloud stack for confidential VMs（同じ疑問が出ている議論）](https://news.ycombinator.com/item?id=44995234)
- [JITとAOTの違いを5問で確かめる（3分クイズの1本目）](/explore/jit-aot-quiz)
- [SEV-SNPの最小TCBをどの値にするか Mior対策を実機なしで検査](/articles/sev-snp-min-tcb-go-sev-guest)
