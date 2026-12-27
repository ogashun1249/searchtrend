package controls

import (
	"testing"

	"github.com/google/go-sev-guest/abi"
	spb "github.com/google/go-sev-guest/proto/sevsnp"
	"github.com/google/go-sev-guest/validate"
	"github.com/google/go-sev-guest/verify"
	"github.com/google/go-sev-guest/verify/testdata"
	"github.com/google/go-sev-guest/verify/trust"
)

func mk(t *testing.T, raw []byte, certs bool) (*spb.Attestation, *verify.Options) {
	r, err := abi.ReportToProto(raw)
	if err != nil {
		t.Fatal(err)
	}
	a := &spb.Attestation{Report: r, CertificateChain: &spb.CertificateChain{}}
	if certs {
		root := trust.AMDRootCertsProduct("Milan")
		if err := root.FromKDSCertBytes(trust.AskArkMilanVcekBytes); err != nil {
			t.Fatal(err)
		}
		a.CertificateChain = &spb.CertificateChain{VcekCert: testdata.VcekBytes, AskCert: root.ProductCerts.Ask.Raw, ArkCert: root.ProductCerts.Ark.Raw}
	}
	o := verify.DefaultOptions()
	o.DisableCertFetching = true
	o.Product = &spb.SevProduct{Name: spb.SevProduct_SEV_PRODUCT_MILAN}
	return a, o
}

func TestControls(t *testing.T) {
	a, o := mk(t, testdata.AttestationBytes, false)
	t.Logf("no certs: %v", verify.SnpAttestation(a, o))

	// REPORTED_TCB (offset 0x180, 8 bytes LE); byte 6 is the SNP value. Signature must break.
	raw := append([]byte(nil), testdata.AttestationBytes...)
	t.Logf("SNP byte before: %d", raw[0x186])
	raw[0x186] = 0x1F
	a, o = mk(t, raw, true)
	t.Logf("SNP byte altered, signature check: %v", verify.SnpAttestation(a, o))

	a, o = mk(t, testdata.AttestationBytes, true)
	o.Product = nil
	t.Logf("Product unset: %v", verify.SnpAttestation(a, o))

	p, _ := abi.ParseSnpPolicy(a.Report.Policy)
	t.Logf("sample policy: %+v", p)
	t.Logf("validate, no MinimumTCB: %v", validate.SnpAttestation(a, &validate.Options{GuestPolicy: p}))
	t.Logf("validate, zero Options: %v", validate.SnpAttestation(a, &validate.Options{}))
	t.Logf("mitigation vectors: launch=%#x current=%#x", a.Report.GetLaunchMitVector(), a.Report.GetCurrentMitVector())
}
