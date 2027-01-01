---
title: "SEV-SNP minimum TCB: checking the Mior fix values without hardware"
keyword: SEV-SNP
slug: sev-snp-min-tcb-go-sev-guest
date: 2026-12-27
level: Intermediate
description: AMD's fixed values for the Mior attack on SEV-SNP are 0x1F (EPYC 7003) and 0x1E (8004, 9004). We ran the minimum TCB check in go-sev-guest, no hardware.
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
source_sha: 7fa9d6dba507
---

> **Key points**
> - AMD has published the fixed values for the Mior attack, so you can set a numeric floor for accepting a {{confidential VM|A virtual machine whose memory is encrypted so that even the cloud provider running it cannot read its contents}}.
> - In our local check, **with no minimum specified, even an old sample report passed without an error**.
> - It helps people who build the check that runs before keys or personal data go to a confidential VM decide the conditions for {{EPYC|The product name of AMD's server CPUs}} 7003, 8004 and 9004.

## Overview: the Mior attack on SEV-SNP and the fixed values

On November 10, 2026, AMD released bulletin AMD-SB-3059 about "Mior" ({{CVE-2026-0462|A worldwide common number assigned to a discovered weakness}}), an attack on {{SEV-SNP|A feature of AMD CPUs for running confidential VMs. It encrypts memory and also prevents it from being rewritten}}. A malicious {{hypervisor|Software that runs and manages multiple virtual machines on one server}} may be able to rewrite a VM's memory. The Hacker News reports that the proof of what was booted can also be forged.

According to a [Cloud Security Alliance research note](https://labs.cloudsecurityalliance.org/research/csa-research-note-mior-skyfall-sev-snp-confidential-ai-20261/) (CSA, 2026-11-14), users cannot fix this from inside the VM. The main measure is to identify unfixed servers and not give them secrets. The values that serve as the marker are in the bulletin.

| Product | SNP value after the fix | SEV firmware |
|---|---|---|
| EPYC 7003 | 0x1F | 1.3A.03 |
| EPYC 8004, 9004 | 0x1E | 1.3A.4 |
| EPYC 8005, 9005 (not covered by the steps below) | 0x8 | 1.3A.0A |

`0x` marks a hexadecimal number: 0x1F is 31 and 0x1E is 30.

There are two kinds of dates. The SEV {{firmware|Software built into a device that runs below the OS}} is dated August 12, 2026. For {{PI|The set of CPU initialization software that AMD gives server makers. It is the material for the BIOS}}, December 2026 is AMD's target for handing it to makers. It is not the day a {{BIOS|Software that runs right after power-on and prepares the device}} reaches users. We have not confirmed whether it shipped on schedule.

## How it works: compare the report's value with a minimum TCB

![The flow from a report through signature verification and the minimum TCB check to handing over secrets](fig:how-it-works)

A confidential VM can produce a {{report|Data describing what booted on what foundation, signed by a dedicated processor inside the CPU}} that states its own condition. It contains the version numbers of the {{TCB|Trusted Computing Base. The set of components you have no choice but to trust for security. Here it means their version numbers}}.

The check has two stages.

1. verify: confirm that the {{signature|An electronic mark used to confirm that the author is genuine and the data was not altered afterwards}} and certificates lead back to AMD.
2. validate: compare whether the version numbers are at least the minimum you decided.

validate does not look at the signature, so always run verify first.

### Why 9005 is left out

In v0.15.0, {{go-sev-guest|A Go library made by Google for reading and verifying SEV-SNP reports}}, which we use here, always reads the SNP value from {{bits|A single digit of 0 or 1 handled by a computer. Here the rightmost end of a 64-digit number is counted as number 0}} 55 to 48. In [AMD's specification 56860](https://www.amd.com/content/dam/amd/en/documents/developer/56860.pdf) (Rev. 1.58), 7003 and 9004 use this position, but 9005 uses bits 31 to 24.

![Where the SNP value sits differs. v0.15.0 reads the 9005 value from the wrong place](fig:before-after)

As a result, in v0.15.0, even a patched 9005 fails when you set the correct 0x8 as the minimum.

8004 is not named in the specification's tables. Its PI in the bulletin is the same as for 9004, so the author's view is that the layout is probably the same. 8005 was also left out on the assumption that its layout matches 9005, because its PI in the bulletin is the same TurinPI (unconfirmed).

## Hands-on: trying the minimum TCB with go-sev-guest

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Ubuntu 24.04.5 LTS (x86_64) |
| Go | 1.27.5 |
| Library | go-sev-guest v0.15.0 (latest release as of 2026-12-26) |
| Data | Sample report and certificates for 7003 (Milan) bundled with the library |

### Steps

The working directory for every step is `~/snpcheck`.

1. Create the working directory and move into it.

```bash
mkdir -p ~/snpcheck && cd ~/snpcheck
```

2. Save the following code as `main.go`.

```{ .go title="~/snpcheck/main.go" }
// Verify the bundled sample report without a network and compare it with a minimum TCB.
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
	// 1. Read the raw report and split REPORTED_TCB into its components
	report, err := abi.ReportToProto(testdata.AttestationBytes)
	if err != nil {
		log.Fatal(err)
	}
	tcb := kds.DecomposeTCBVersion(kds.TCBVersion(report.GetReportedTcb()))
	fmt.Printf("report version=%d reported_tcb=0x%016x\n", report.GetVersion(), report.GetReportedTcb())
	fmt.Printf("bootloader=%d tee=%d snp=%d microcode=%d\n", tcb.BlSpl, tcb.TeeSpl, tcb.SnpSpl, tcb.UcodeSpl)

	// 2. Attach the certificates and verify the signature and chain (no fetch from KDS)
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

	// 3. Validate while changing only the SNP value of the minimum TCB
	policy, err := abi.ParseSnpPolicy(report.GetPolicy())
	if err != nil {
		log.Fatal(err)
	}
	for _, min := range []uint8{4, 5, 6, 0x1F} {
		err := validate.SnpAttestation(att, &validate.Options{
			GuestPolicy: policy, // Allows the sample's value as is. Decide your own in production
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

3. Initialize it as a Go project.

```bash
go mod init example.com/snpcheck
```

4. Fetch the library at a specific version.

```bash
go get github.com/google/go-sev-guest@v0.15.0
```

5. Bring in the remaining dependencies (`go get` alone is not enough).

```bash
go mod tidy
```

6. Run it.

```bash
go run .
```

### Results

```text
report version=2 reported_tcb=0x4405000000000002
bootloader=2 tee=0 snp=5 microcode=68
verify: OK
min snp=0x04: OK
min snp=0x05: OK
min snp=0x06: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:6 UcodeSpl:0} in at least one component
min snp=0x1F: NG: the report's REPORTED_TCB {BlSpl:2 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:5 UcodeSpl:68} is lower than the policy minimum TCB {BlSpl:0 TeeSpl:0 Spl4:0 Spl5:0 Spl6:0 Spl7:0 SnpSpl:31 UcodeSpl:0} in at least one component
```

The sample's SNP value is 5, so it fails at 6. It is natural that it fails at 0x1F, because the sample is old. The result was the same with the network disconnected (fetching the library needs it).

| What we changed | Result |
|---|---|
| No minimum specified | No error |
| Rewrote the report's SNP value to 0x1F | Signature verification failed |
| Passed no certificate (automatic fetching also off) | `missing VCEK certificate` |
| Left the validate settings empty | `found unauthorized debug capability` |

The last row held us up a little. The sample is a report from a VM that allowed debugging. The code above allows the sample's settings as they are. **If you copy it into production, debuggable VMs also pass**, so decide `GuestPolicy` yourself.

Next are synthetic values containing only the fixed values, laid out as in the specification. They are not reports from real machines.

| Synthetic value | Value read by v0.15.0 | Minimum 0x08 | Minimum 0x1E | Minimum 0x1F |
|---|---|---|---|---|
| 0x1F on 7003 | 0x1F | Passes | Passes | Passes |
| 0x1E on 9004 | 0x1E | Passes | Passes | Fails |
| 0x8 on 9005 | 0x00 | Fails | Fails | Fails |

Using one minimum for all products does not work. With 0x1F, a patched 9004 fails. With 0x8, unfixed 7003 and 9004 also pass if their value is 8 or higher.

A way of reading 9005 exists in the main branch under development, but it is unreleased and we have not checked that it works.

### When to enforce the minimum

If you enforce it early, legitimate servers waiting for a BIOS update can also fail.

| Approach | What you get | Cost |
|---|---|---|
| Reject right away | No secrets go to servers below the bar | VMs waiting for updates may become unusable |
| Only log for a set period | You can count servers not yet updated without stopping anything | During that time, secrets may also go to unfixed servers |

The CSA note deals with the same issue and recommends a minimum per product and a setting that rejects anything that does not meet it. It asks for the check to be enforced, not just logged, so a log-only period departs from the CSA's recommendation.

If you still choose it, decide the deadline and which information you will not hand over in the meantime first.

### What this check cannot stop

- For 7003 (Milan), there is a [paper](https://arxiv.org/abs/2605.12990) saying that software alone can extract the root of the signing key and forge reports of any version. If reports are forged, they slip past the minimum TCB check.
- For another attack, Skyfall (CVE-2026-40671), which may leak the contents of a VM's {{registers|Small storage places inside the CPU that temporarily hold values being computed}}, AMD gives no TCB value in bulletin AMD-SB-3061, so no minimum can be set.
- A value at or above the bar does not necessarily mean every countermeasure is in place. The CSA writes that this cannot be told from the bulletin.

According to The Hacker News, the Mior proof of concept was on a single EPYC 9135. The 7003 and 9004 generations may be affected but have not been tested. It is a pity that v0.15.0 cannot handle the 9005 family, where it was demonstrated.

## Summary

- With v0.15.0, limit yourself to 7003, 8004 and 9004, and set a separate minimum per product.
- We have not tested a real confidential VM or the fixed firmware.
- In production, also check for report reuse, the measurement of what was booted, and certificate revocation. The code above does not include these.
- First, open your own verification code and see whether it specifies `MinimumTCB`.

### Where to apply it

| Change | Products and operations it affects | Output we confirmed locally |
|---|---|---|
| Specify a minimum TCB per product | Checks before handing over keys, accepting confidential VMs for AI inference | Yes (sample and synthetic values) |
| The reason for failure comes out as text | Audit records | Yes (the error message for 0x06) |
| Run the check without real hardware | Automated tests of verification code | Yes (succeeded without a network) |

As a small build, it looks usable for a verification service that receives reports, compares them with per-product minimums and records the results (untested). The verification code is 64 lines, an amount that is easy to add to an existing Go service. Confidential VMs are a technology that replaces "trust the provider" with "check the evidence", and it is the user who decides the passing conditions.

For an example of checking GPU partitioned allocation without real hardware, see [Kubernetes 1.38 DRA GPU partitioning: measured without a real GPU](/articles/kubernetes-1-38-dra-partitionable-devices).

## References

- [AMD-SB-3059 (Mior bulletin)](https://www.amd.com/en/resources/product-security/bulletin/AMD-SB-3059.html)
- [AMD-SB-3061 (Skyfall bulletin)](https://www.amd.com/en/resources/product-security/bulletin/AMD-SB-3061.html)
- [AMD 56860 SEV-SNP firmware specification](https://www.amd.com/content/dam/amd/en/documents/developer/56860.pdf)
- [arXiv 2605.12990 (extracting Milan keys)](https://arxiv.org/abs/2605.12990)
- [google/go-sev-guest](https://github.com/google/go-sev-guest)
- [CSA research note](https://labs.cloudsecurityalliance.org/research/csa-research-note-mior-skyfall-sev-snp-confidential-ai-20261/)
- [The Hacker News report (2026-11-13)](https://thehackernews.com/2026/11/new-mior-and-skyfall-attacks-let-rogue.html)
