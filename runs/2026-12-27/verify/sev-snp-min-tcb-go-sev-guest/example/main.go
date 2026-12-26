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
