---
title: SEV-SNPの最小TCBをどの値にするか Mior対策を実機なしで検査
keyword: SEV-SNP
slug: sev-snp-min-tcb-go-sev-guest
date: 2026-12-27
level: 中級
description: SEV-SNPへの攻撃Miorの修正後の値は、EPYC 7003が0x1F、8004と9004が0x1E。最小TCBの検査をgo-sev-guestで実機なしで動かし、入れる時期の決め方と防げない攻撃をまとめました。
category: security
tags: [sev-snp, confidential computing, amd epyc, go]
stack: [go-sev-guest v0.15.0, Go 1.27.5, AMD SEV-SNP, Ubuntu 24.04]
sources:
  - https://www.amd.com/en/resources/product-security/bulletin/AMD-SB-3059.html
  - https://www.amd.com/en/resources/product-security/bulletin/AMD-SB-3061.html
  - https://www.amd.com/content/dam/amd/en/documents/developer/56860.pdf
  - https://arxiv.org/abs/2605.12990
  - https://github.com/google/go-sev-guest
  - https://labs.cloudsecurityalliance.org/research/csa-research-note-mior-skyfall-sev-snp-confidential-ai-20261/
  - https://thehackernews.com/2026/11/new-mior-and-skyfall-attacks-let-rogue.html
verify_dir: runs/2026-12-27/verify/sev-snp-min-tcb-go-sev-guest
---

> **この記事のポイント**
> - 攻撃 Mior の修正後の値を AMD が公開し、{{機密 VM|メモリを暗号化し、動かしているクラウド事業者からも中身を守る仮想マシン}}を受け入れる最低ラインを数値で決められます。
> - 手元の検査では、**最小値を指定しないと、古い見本のレポートもエラーなしで通りました**。
> - 機密 VM に鍵や個人情報を渡す前の検査を作る人が、{{EPYC|AMD のサーバー向け CPU の製品名}} 7003・8004・9004 の条件を決める時に使えます。

## 解説：SEV-SNP への攻撃 Mior と、修正後の値

{{SEV-SNP|AMD の CPU で機密 VM を動かす機能。メモリの暗号化に加え、書き換えも防ぐ}} への攻撃「Mior」（{{CVE-2026-0462|見つかった弱点に付く、世界共通の番号}}）について、AMD が 2026 年 11 月 10 日に勧告 AMD-SB-3059 を出しました。悪意のある{{ハイパーバイザー|1台のサーバーで複数の仮想マシンを動かし、管理するソフト}}が、VM のメモリを書き換えられるおそれがあります。The Hacker News は、起動した中身の証明も偽れると報じています。

[Cloud Security Alliance の英語の資料](https://labs.cloudsecurityalliance.org/research/csa-research-note-mior-skyfall-sev-snp-confidential-ai-20261/)（CSA、2026-11-14）によると、利用者は VM の中から修正できません。主な手立ては、修正前のサーバーを見分けて秘密情報を渡さないことです。その目印の値が、勧告に載っています。

| 製品 | 修正後の SNP の値 | SEV ファームウェア |
|---|---|---|
| EPYC 7003 | 0x1F | 1.3A.03 |
| EPYC 8004・9004 | 0x1E | 1.3A.4 |
| EPYC 8005・9005（下の手順の対象外） | 0x8 | 1.3A.0A |

`0x` は16進数の印で、0x1F は 31、0x1E は 30 です。

日付は2種類あります。SEV {{ファームウェア|機器に組み込まれ、OS より下で動くソフト}}は 2026 年 8 月 12 日付です。一方、{{PI|AMD がサーバーメーカーに渡す、CPU の初期化用ソフト一式。BIOS の材料になる}} は、2026 年 12 月が AMD からメーカーへ渡す目標です。利用者に {{BIOS|電源を入れた直後に動き、機器を準備するソフト}} が届く日ではありません。予定どおり出たかは未確認です。

## 技術のしくみ：レポートの値を最小 TCB と比べる

![レポートが署名の検証と最小 TCB の照合を通り、秘密情報が渡るまでの流れ](fig:how-it-works)

機密 VM は、自分の状態を書いた{{レポート|どんな土台で何が起動したかを、CPU 内の専用プロセッサーが署名して示すデータ}}を出せます。その中に {{TCB|Trusted Computing Base。安全のために信頼するしかない部品の集まり。ここではその版番号}} の版番号が入っています。

検査は2段階です。

1. verify: {{署名|作った人が本物で、後から書き換えられていないことを確かめるための電子的な印}}と証明書が AMD につながるかを確かめる。
2. validate: 版番号が、自分で決めた最小値以上かを比べる。

validate は署名を見ないので、必ず verify を先に行います。

### 9005 を対象外にした理由

今回使う {{go-sev-guest|SEV-SNP のレポートを読み、検証するための Google 製の Go ライブラリ}} の v0.15.0 は、SNP の値を常に 55〜48 {{ビット|コンピューターが扱う 0 か 1 の1桁。ここでは64桁の数の右端を 0 番目と数える}}目から読みます。[AMD の仕様書 56860](https://www.amd.com/content/dam/amd/en/documents/developer/56860.pdf)（Rev. 1.58）では、7003 と 9004 はこの位置ですが、9005 は 31〜24 ビット目です。

![SNP の値が入る位置の違い。v0.15.0 は 9005 の値を別の場所から読む](fig:before-after)

そのため v0.15.0 では、最小値に正しい 0x8 を入れても、修正済みの 9005 が落ちます。

8004 は仕様書の表に名前がありません。勧告の PI が 9004 と同じなので、同じ並びだろうというのは筆者の見立てです。8005 も、勧告の PI が 9005 と同じ TurinPI なので、同じ並びとみて外しました（未確認）。

## 実践：go-sev-guest で最小 TCB を試す

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Ubuntu 24.04.5 LTS（x86_64） |
| Go | 1.27.5 |
| ライブラリ | go-sev-guest v0.15.0（2026-12-26 時点の最新リリース） |
| データ | ライブラリに同梱された 7003（Milan）用の見本レポートと証明書 |

### 手順

作業ディレクトリは、すべて `~/snpcheck` です。

1. 作業ディレクトリを作って移動します。

```bash
mkdir -p ~/snpcheck && cd ~/snpcheck
```

2. 次のコードを `main.go` として保存します。

```{ .go title="~/snpcheck/main.go" }
// 同梱の見本レポートを、ネットワークなしで検証し、最小 TCB と照合する。
package main

import (
	"fmt"
	"log"

	"github.com/google/go-sev-guest/abi"
	"github.com/google/go-sev-guest/kds"
	spb "github.com/google/go-sev-guest/proto/sevsnp"
	"github.com/google/go-sev-guest/validate"
	"github.com/google/go-sev-guest/verify"
	"github.com/google/go-sev-guest/verify/testdata"
	"github.com/google/go-sev-guest/verify/trust"
)

func main() {
	// 1. 生のレポートを読み、REPORTED_TCB を部品ごとに分ける
	report, err := abi.ReportToProto(testdata.AttestationBytes)
	if err != nil {
		log.Fatal(err)
	}
	tcb := kds.DecomposeTCBVersion(kds.TCBVersion(report.GetReportedTcb()))
	fmt.Printf("report version=%d reported_tcb=0x%016x\n", report.GetVersion(), report.GetReportedTcb())
	fmt.Printf("bootloader=%d tee=%d snp=%d microcode=%d\n", tcb.BlSpl, tcb.TeeSpl, tcb.SnpSpl, tcb.UcodeSpl)

	// 2. 証明書を添えて、署名と証明書の連なりを検証する（KDS へは取りに行かない）
	root := trust.AMDRootCertsProduct("Milan")
	if err := root.FromKDSCertBytes(trust.AskArkMilanVcekBytes); err != nil {
		log.Fatal(err)
	}
	att := &spb.Attestation{
		Report: report,
		CertificateChain: &spb.CertificateChain{
			VcekCert: testdata.VcekBytes,
			AskCert:  root.ProductCerts.Ask.Raw,
			ArkCert:  root.ProductCerts.Ark.Raw,
		},
	}
	vopts := verify.DefaultOptions()
	vopts.DisableCertFetching = true
	vopts.Product = &spb.SevProduct{Name: spb.SevProduct_SEV_PRODUCT_MILAN}
	if err := verify.SnpAttestation(att, vopts); err != nil {
		log.Fatalf("verify: NG: %v", err)
	}
	fmt.Println("verify: OK")

	// 3. 最小 TCB の SNP の値だけを変えて照合する
	policy, err := abi.ParseSnpPolicy(report.GetPolicy())
	if err != nil {
		log.Fatal(err)
	}
	for _, min := range []uint8{4, 5, 6, 0x1F} {
		err := validate.SnpAttestation(att, &validate.Options{
			GuestPolicy: policy, // 見本の値をそのまま許す。本番では自分で決める
			MinimumTCB:  kds.TCBParts{SnpSpl: min},
		})
		if err != nil {
			fmt.Printf("min snp=0x%02X: NG: %v\n", min, err)
			continue
		}
		fmt.Printf("min snp=0x%02X: OK\n", min)
	}
}
```

3. Go のプロジェクトとして初期化します。

```bash
go mod init example.com/snpcheck
```

4. 版を指定してライブラリを取得します。

```bash
go get github.com/google/go-sev-guest@v0.15.0
```

5. 残りの依存関係をそろえます（`go get` だけでは足りません）。

```bash
go mod tidy
```

6. 実行します。

```bash
go run .
```

### 結果

```text
report version=2 reported_tcb=0x4405000000000002
bootloader=2 tee=0 snp=5 microcode=68
verify: OK
min snp=0x04: OK
min snp=0x05: OK
min snp=0x06: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:6 UcodeSpl:0} in at least one component
min snp=0x1F: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:31 UcodeSpl:0} in at least one component
```

見本の SNP の値は 5 なので、6 で落ちます。0x1F で落ちるのは、見本が古いので当然です。ネットワークを切っても同じ結果でした（ライブラリの取得には必要です）。

| 変えたこと | 結果 |
|---|---|
| 最小値を指定しない | エラーなし |
| レポートの SNP の値を 0x1F に書き換える | 署名の検証で失敗 |
| 証明書を渡さない（自動取得も切る） | `missing VCEK certificate` |
| validate の設定を空にする | `found unauthorized debug capability` |

最後の行で少し詰まりました。見本が、デバッグを許可した VM のレポートだったためです。上のコードは見本の設定をそのまま許しています。**本番に写すとデバッグできる VM も通る**ので、`GuestPolicy` は自分で決めてください。

次は、仕様書の並びに合わせて修正後の値だけを入れた合成値です。実機のレポートではありません。

| 合成した値 | v0.15.0 が読んだ値 | 最小 0x08 | 最小 0x1E | 最小 0x1F |
|---|---|---|---|---|
| 7003 の 0x1F | 0x1F | 通る | 通る | 通る |
| 9004 の 0x1E | 0x1E | 通る | 通る | 落ちる |
| 9005 の 0x8 | 0x00 | 落ちる | 落ちる | 落ちる |

1つの最小値を全製品に使うと失敗します。0x1F では修正済みの 9004 が落ちます。0x8 では、修正前の 7003 や 9004 も値が 8 以上なら通ります。

9005 用の読み方は開発中の main 版にありますが、未リリースで、動作は確かめていません。

### いつ最小値を入れるか

早く入れると、BIOS の更新を待つ正規のサーバーも落ちえます。

| 進め方 | 得るもの | 代償 |
|---|---|---|
| すぐ拒否する | 基準未満のサーバーに秘密情報を渡さない | 更新待ちの VM が使えなくなりうる |
| 期間を決めて記録だけにする | 止めずに、未更新のサーバーを数えられる | その間、修正前のサーバーにも秘密情報を渡しうる |

CSA の資料は同じ論点を扱い、製品ごとの最小値と、満たさなければ拒否する設定を勧めています。検査は記録するだけでなく強制するよう求めており、記録だけの期間は CSA の勧めから外れます。

それでも選ぶなら、期限と、その間に渡さない情報を先に決めます。

### この検査で防げないもの

- 7003（Milan）では、ソフトだけで署名鍵の元を取り出し、どの版のレポートも偽造できるという[論文](https://arxiv.org/abs/2605.12990)があります。偽造されると、最小 TCB の検査はすり抜けられます。
- VM の{{レジスター|CPU の中にある、計算中の値を一時的に置く小さな記憶場所}}の中身が漏れるおそれのある別の攻撃 Skyfall（CVE-2026-40671）は、AMD が勧告 AMD-SB-3061 で TCB の値を示していないので、最小値を決められません。
- 値が基準以上でも、対策がすべて済んだとは限りません。CSA は、勧告からは分からないと書いています。

The Hacker News によると、Mior の実証は EPYC 9135 の1台です。7003 や 9004 の世代は影響の可能性があるものの、試されていません。その実証済みの 9005 系を v0.15.0 で扱えないのは、惜しい点です。

## まとめ

- v0.15.0 で扱うのは 7003・8004・9004 に絞り、最小値を製品ごとに分けます。
- 実際の機密 VM と、修正後のファームウェアは未検証です。
- 本番では、レポートの使い回し、起動した中身の測定値、証明書の失効も確かめます。上のコードには入っていません。
- まず自分の検査コードを開き、`MinimumTCB` を指定しているかを見てください。

### 活かし方

| 変更点 | 効く製品・運用 | 手元で確かめた出力の有無 |
|---|---|---|
| 製品別の最小 TCB を指定 | 鍵を渡す前の検査、AI 推論用の機密 VM の受け入れ | あり（見本と合成値） |
| 落ちた理由が文字で出る | 監査の記録 | あり（0x06 のエラー文） |
| 実機なしで検査を動かす | 検査コードの自動テスト | あり（ネットワークなしで成功） |

小さく作るなら、レポートを受け取り、製品別の最小値と比べて結果を残す検査サービスに使えそうです（未検証）。検証コードは 64 行で、既存の Go のサービスにも足しやすい量です。機密 VM は「事業者を信じる」を「証拠を確かめる」に替える技術で、合格の条件を決めるのは利用者です。

GPU の分割割り当てを実機なしで確かめた例は、[Kubernetes 1.38 DRAのGPU分割 実GPUなしで割り当てを実測](/articles/kubernetes-1-38-dra-partitionable-devices)で扱っています。

## 参考リンク

- [AMD-SB-3059（Mior の勧告）](https://www.amd.com/en/resources/product-security/bulletin/AMD-SB-3059.html)
- [AMD-SB-3061（Skyfall の勧告）](https://www.amd.com/en/resources/product-security/bulletin/AMD-SB-3061.html)
- [AMD 56860 SEV-SNP ファームウェア仕様書](https://www.amd.com/content/dam/amd/en/documents/developer/56860.pdf)
- [arXiv 2605.12990（Milan の鍵の取り出し）](https://arxiv.org/abs/2605.12990)
- [google/go-sev-guest](https://github.com/google/go-sev-guest)
- [CSA の調査メモ（英語）](https://labs.cloudsecurityalliance.org/research/csa-research-note-mior-skyfall-sev-snp-confidential-ai-20261/)
- [The Hacker News の報道（2026-11-13）](https://thehackernews.com/2026/11/new-mior-and-skyfall-attacks-let-rogue.html)
