---
topic: sev-snp-min-tcb-go-sev-guest
result: success
environment: Ubuntu 24.04.5 LTS（カーネル 6.18.44、x86_64）、Go 1.27.5、go-sev-guest v0.15.0。/dev/sev-guest と /dev/sev は無い（SEV-SNP の実機ではない）
---
success は「同梱の見本レポートを手元で検証し、最小 TCB と照合できた」という範囲。実機の機密 VM と、Mior の修正後ファームウェアは確かめていない。

## 試したこと
### 実行した
1. 空のディレクトリで `go mod init`、`go get github.com/google/go-sev-guest@v0.15.0`、`go mod tidy`、`go mod verify`。照合は既定の sum.golang.org と go.sum。
2. 同梱の `verify/testdata/attestation.bin` を `abi.ReportToProto` で読み、REPORTED_TCB を分解。
3. VCEK・ASK・ARK を渡し、`DisableCertFetching = true`、製品 Milan で `verify.SnpAttestation`。ネットワークを切った名前空間（`unshare -rn`）でも実行。
4. `validate.SnpAttestation` で SNP の最小値を 4・5・6・0x1F に変えて照合。
5. 対照: 証明書なし、レポートの SNP の値を 0x1F に書き換え、Product 未指定、MinimumTCB 未指定、Options が空。
6. 合成値: AMD 56860 の並びで修正後の値を作り、v0.15.0 の `DecomposeTCBVersion` と `TCBPartsLE` に渡した。

### 実行していない
- 実機の SEV-SNP、クラウドの機密 VM の現在の値、修正後ファームウェアの本物のレポート。
- Mior・Skyfall・BadFuse の攻撃（再現しない方針）。
- 証明書の失効確認（`CheckRevocations` は既定の false のまま）。
- Mitigation Bit の検査。見本は version 2 で、読めた値は launch・current とも 0。
- go-sev-guest の main 版（ソースを読んだだけ）、9005 向けの手順、Linux 7.5 の新機能、TDX・GPU・Trustee。

## 結果
- レポートの分解: 動いた。`report version=2 reported_tcb=0x4405000000000002`、`bootloader=2 tee=0 snp=5 microcode=68`
- オフライン検証: 動いた。`verify: OK`
- 最小 TCB の照合: 動いた。

| SNP の最小値 | 結果（見本の値は 5） |
|---|---|
| 0x04 | OK |
| 0x05 | OK |
| 0x06 | NG |
| 0x1F | NG（古い見本なので当然。発見として書かない） |

0x06 の実際の出力:
```text
min snp=0x06: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:6 UcodeSpl:0} in at least one component
```

- 対照:

| 条件 | 出力 |
|---|---|
| 証明書なし（取得も切る） | `missing VCEK certificate` |
| レポートの SNP の値を 0x1F に書き換え | `report signature verification error: x509: ECDSA verification failure` |
| MinimumTCB を指定しない | エラーなし（最小値は確かめられない） |
| validate の Options が空 | `found unauthorized debug capability`（見本はデバッグ許可のため） |
| verify の Product を指定しない | エラーなし（見本は Milan） |

- 合成値（**実機のレポートではない**。SNP 以外の値は 0）:

| 合成した製品と修正後の値 | v0.15.0 が読む SNP | 最小 0x08 | 最小 0x1E | 最小 0x1F |
|---|---|---|---|---|
| EPYC 7003、0x1F | 0x1F | 通る | 通る | 通る |
| EPYC 9004、0x1E | 0x1E | 通る | 通る | 落ちる |
| EPYC 9005、0x8 | 0x00（0x08 は Spl5 に入る） | 落ちる | 落ちる | 落ちる |

## 記事で使える事実（実測・確認済み）
実測:
- 見本の検証と照合は、実機もネットワークも無しで動く（モジュールの取得には必要）。コードは 64 行。
- 最小 TCB を指定しなければ、検証も照合もエラーにならず、古い値でも通る。
- v0.15.0 は SNP の値を常に 55:48 ビットから読む（`kds/kds.go` 235・249 行）。AMD 56860 Rev. 1.58 の表3では Turin の SNP は 31:24 ビット、表4の Genoa・Milan は 55:48 ビット。そのため `SnpSpl: 0x8` は修正済みの 9005 でも落ちる（合成値で確認）。**9005 は手順の対象外にする。**
- 2026-12-26 時点の最新リリースは v0.15.0。main（`v0.15.1-0.20261211215131-5461d8aa4b86`）の `kds.go` には Turin 用に 31:24 ビットを読む処理がある。未リリースで、動作は確かめていない。

AMD-SB-3059（Mior、CVE-2026-0462 だけ。2026-11-10 初版。SEV-SNP のみ影響）:

| 製品 | TCB[SNP] | SEV ファームウェア（2026-08-12） | PI（目標 2026年12月） |
|---|---|---|---|
| EPYC 7003 | 0x1F | 1.3A.03 | MilanPI-SP3_1.0.0.L |
| EPYC 8004 | 0x1E | 1.3A.4 | GenoaPI_1.0.0.K |
| EPYC 9004 | 0x1E | 1.3A.4 | GenoaPI_1.0.0.K |
| EPYC 8005 | 0x8 | 1.3A.0A | TurinPI_1.0.0.C |
| EPYC 9005 | 0x8 | 1.3A.0A | TurinPI_1.0.0.C |

- PI は AMD が OEM に渡す目標で、利用者に BIOS が届く日ではない。組み込み向けは版が未定で、目標は 2027年2月。PI が 12月中に実際に出たかは確かめていない。
- AMD-SB-3061（Skyfall、CVE-2026-40671）はマイクロコードと PI の版を示し、TCB の値を示していない。したがって最小値を決められない。PI の目標は 2026年11月で、3059 と違う。
- arXiv 2605.12990（2026-05-13）の要旨: EPYC Milan で、ソフトだけでハードウェアの根の鍵の元を取り出し、どのファームウェア版でも有効なレポートを偽造できる。この場合、最小 TCB の検査はすり抜けられる。見本も Milan 用。
- The Hacker News: Mior の実証は EPYC 9135（Zen 5）1台。Zen 3・Zen 4 は影響の可能性があるが試されていない。
- CSA の資料は同じ論点を扱い、製品ごとの最小値と、基準未満を拒否する設定（fail closed）を勧める。修正後の TCB を示す機器が完全に対策済みかは勧告から分からない、とも書いている（要約で確認。引用する時は原文を開くこと）。

## 記事で使えるコード
`example/main.go`（64 行。`go mod init example.com/snpcheck`、`go get github.com/google/go-sev-guest@v0.15.0`、`go mod tidy`、`go run .` の順）
```go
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
補助: `layout-synthetic/main.go`（合成値の表）、`controls/main_test.go`（対照）。全出力は `log.md`。

## 注意点・ハマりどころ
- 1つの最小値を全製品に使わない。0x1F にすると、修正後の 9004（0x1E）も落ちる（合成値で確認）。0x8 にすると、修正前の 7003・9004 でも SNP の値が 8 以上なら通ってしまう。
- このコードはレポートの policy をそのまま許可値にしている。見本はデバッグが許可されているので、本番に写すとデバッグ可能な VM も通る。許可する policy は自分で決める。
- 署名の検証（verify）を先に行う。validate は証明書も署名も確かめない（ソースのコメントに明記）。
- `go get` の後に `go mod tidy` が要る。
- 本番では、REPORT_DATA（使い回しの防止）、MEASUREMENT（起動した中身）、失効も確かめる。この例では確かめていない。
- 記録だけにする期間は、修正前のホストにも秘密情報を渡しうる。CSA の「すぐ拒否」と並べて示す（d-20261225-4 の条件）。
- Mitigation Bit: v0.15.0 には下限を指定する項目（`MinimumCurrentMitigationVector` など）があるが、勧告の「Mitigation Bit=8」を何ビット目として指定するかは未確認。使い方は書かない。
- 56860 の表4は Genoa と Milan だけを挙げ、8004 の名は無い。8004 を同じ並びとするのは、勧告で PI が GenoaPI であることからの見立て。合成値でも 8004 は試していない。
- 56860.pdf は公式サイトから取得したが、公開チェックサムを見つけておらず照合できず。

## 参照した一次情報
- https://www.amd.com/en/resources/product-security/bulletin/AMD-SB-3059.html
- https://www.amd.com/en/resources/product-security/bulletin/AMD-SB-3061.html
- https://www.amd.com/content/dam/amd/en/documents/developer/56860.pdf （Rev. 1.58、2025年5月、2.2節 表3・表4）
- https://arxiv.org/abs/2605.12990
- https://github.com/google/go-sev-guest （v0.15.0 のソースは Go の公式プロキシから取得）
- https://raw.githubusercontent.com/google/go-sev-guest/main/kds/kds.go

二次情報:
- https://labs.cloudsecurityalliance.org/research/csa-research-note-mior-skyfall-sev-snp-confidential-ai-20261/
- https://thehackernews.com/2026/11/new-mior-and-skyfall-attacks-let-rogue.html
