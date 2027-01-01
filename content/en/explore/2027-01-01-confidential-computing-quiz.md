---
type: explore
series: quiz
title: "Confidential computing quiz: 5 questions on what the cloud cannot see"
slug: confidential-computing-quiz
date: 2027-01-01
description: What does confidential computing protect, and what not? Who checks attestation? A 3-minute, five-question quiz based on standards and Linux kernel docs.
keyword: confidential computing
tags: [confidential computing, tee, attestation, security, quiz]
sources:
  - https://confidentialcomputing.io/wp-content/uploads/sites/10/2023/03/CCC_outreach_whitepaper_updated_November_2022.pdf
  - https://docs.kernel.org/security/snp-tdx-threat-model.html
  - https://www.rfc-editor.org/rfc/rfc9334.html
source_sha: 8cc52c234144
---

![A five-question, four-choice quiz on what confidential computing protects and how attestation works](widget:quiz)

The answers are written below this point. Try the five questions above first.

## What does this technology do?

There is a problem when someone else's server processes your data. Data stored on disk can be encrypted. Data flowing over a network can be encrypted too. But at the moment of computation, data sits in memory as is. There was no way to protect it from people in a position to look there, such as whoever manages the server, or someone who has stolen administrator privileges.

Confidential computing protects this "while being processed" state by computing inside a protected area created by the CPU hardware. This area is called a {{TEE|Trusted Execution Environment. A protected execution area created by the CPU. Its memory cannot be read from outside}}. The Confidential Computing Consortium white paper defines it as the protection of data in use using a hardware-based, attested TEE.

Note that this is not a magic box. What it protects is clearly defined, and some things are left outside that scope. And you do not know whether the area is genuine until you check. Questions 2 onward in the quiz ask about this.

## Answers and explanations

### Question 1: Which state of data is newly protected?

The answer is "Data while it is being processed (in use)".

The white paper sorts data into three states: in transit, at rest and in use. Its starting point is that ways to protect the first two are already widely used, and the third is the new frontier.

### Question 2: Can the cloud side stop a confidential VM?

The answer is "Yes. Denial of service is outside what is protected".

The Linux kernel threat model document says the host has full control over the confidential VM's resources (CPU time, available memory, network bandwidth and so on) and can refuse access at any time. It therefore states that {{DoS|Denial of Service. An attack that stops or slows processing so that something cannot be used}} by the host is out of scope for this threat model.

The white paper says the same in other words. Attacks on availability (DoS and DDoS) are not addressed by the threat model of today's hardware-based TEEs, and are left for software or service providers to handle separately.

In other words, what is protected is the secrecy of the contents (confidentiality) and that they cannot be rewritten (integrity). Continued operation (availability) remains a separate problem. It is more accurate to read this not as "you no longer need to trust the cloud provider", but only as "you no longer need to trust them in order to keep your data from being read".

### Question 3: Who appraises attestation?

The answer is "Verifier".

A standard called RFC 9334 organizes the roles that appear in an attestation exchange.

| Role | What it does |
|---|---|
| Attester | Creates Evidence about its own state |
| Verifier | Appraises the Evidence and produces an Attestation Result |
| Relying Party | Receives the Attestation Result and decides what to actually do |
| Endorser | Issues information vouching for the Attester's capabilities (often the manufacturer) |

The table picks out the main items from the definitions in section 4.1 of RFC 9334 and summarizes them briefly.

This division is useful because it shows "whom you are trusting". For example, when handing a secret key to a confidential VM in the cloud, your own server holding the key is the Relying Party, and the system that checks the certificate chain and reference values and decides pass or fail is the Verifier. Who runs the Verifier changes whom you trust. The same point is being discussed on an overseas technical forum, in the form of how you can believe nothing else has been placed in between, and whether you verify the attestation on equipment you trust ([discussion on Hacker News](https://news.ycombinator.com/item?id=44995234)).

### Question 4: How do you detect reuse of an old attestation?

The answer is "The appraiser sends a new unpredictable value each time, to be signed".

This value is called a {{nonce|Number used once. A value used only one time. An unpredictable value is created and sent each time}}. Section 10.2 of RFC 9334 describes a method in which the appraising side (the Verifier for Evidence, the Relying Party for an Attestation Result) sends an unpredictable nonce, and the other side returns it included in the signature. If the nonce sent matches the nonce returned, you know the signature was made after the nonce was created.

You might think adding a timestamp would do. The RFC also describes that method (section 10.1), but writes that in many of today's TEEs a trustworthy clock exists only outside the TEE and cannot be trusted from inside it. So a nonce is used instead of the time.

The RFC itself also states the limit. What you learn is only roughly when, and a race condition in which the state changes right after the attestation is made is always possible. Attestation shows that "things were fine up to this moment"; it does not guarantee anything from then on.

### Question 5: From when can boot data from the host be trusted?

The answer is "After attestation confirms them genuine and untampered; untrusted until then".

The Linux kernel threat model document says that the process of creating a confidential VM is normally controlled by the host, which has the means to load the firmware and bootloader images, the kernel image and the kernel boot options into the VM. It then says that all of this data should be treated as untrusted until its integrity and authenticity are established through attestation.

This may be the most easily misunderstood point of this technology. Being able to start a confidential VM is not evidence that its contents are correct. A tampered kernel also boots. Only when you receive the attestation result and check it yourself do you learn whether what booted is what you intended.

## Assumptions and limits

These five questions cover only the entrance to the technology. Here is what they leave out.

- Differences between implementations. AMD SEV-SNP and Intel TDX differ in the form of attestation and in the details of what is protected. The kernel document summarizes what the two have in common.
- Physical attacks and {{side channels|Attacks that infer contents from side effects of computation, such as processing time or power consumption}}. The kernel document says side-channel and speculative execution paths are also part of the attack surface. Attacks on SEV-SNP have actually been reported, which leads to the operational question of how to choose the minimum TCB value ([Choosing the SEV-SNP minimum TCB value](/articles/sev-snp-min-tcb-go-sev-guest)).
- How to read attestation results. Where you get reference values and what you compare them with is the design of the implementation and operations itself.

For all sources, the original text was retrieved on 2027-01-01 and the relevant passages were checked. The summaries are ours and are not the wording of the originals.

## Summary

Confidential computing is a technology that protects data being processed inside a protected area of the CPU. It protects the secrecy and integrity of the contents; not being stopped (availability) is outside its scope. And you do not know whether the protected area is genuine until you receive and appraise the attestation. The kernel document's position is that the boot programs loaded by the host are treated as untrusted until checked. Being able to talk in terms of "what was verified", rather than "it is safe because hardware protects it", makes this technology easier to discuss.

## References

- [Confidential Computing Consortium: Confidential Computing - Hardware-Based Trusted Execution for Applications and Data (white paper updated November 2022, PDF)](https://confidentialcomputing.io/wp-content/uploads/sites/10/2023/03/CCC_outreach_whitepaper_updated_November_2022.pdf)
- [Linux kernel documentation: Confidential Computing threat model for x86 virtualization](https://docs.kernel.org/security/snp-tdx-threat-model.html)
- [RFC 9334: Remote ATtestation procedureS (RATS) Architecture](https://www.rfc-editor.org/rfc/rfc9334.html)
- [RFC 9334 4.1 Roles (role definitions)](https://www.rfc-editor.org/rfc/rfc9334.html#section-4.1)
- [RFC 9334 10.2 Implicit Timekeeping Using Nonces (checking freshness with nonces)](https://www.rfc-editor.org/rfc/rfc9334.html#section-10.2)
- [Hacker News: Rethinking the Linux cloud stack for confidential VMs (a discussion raising the same questions)](https://news.ycombinator.com/item?id=44995234)
- [JIT vs AOT quiz: 5 questions on when code becomes machine code (the first 3-minute quiz)](/explore/jit-aot-quiz)
- [SEV-SNP minimum TCB: checking the Mior fix values without hardware](/articles/sev-snp-min-tcb-go-sev-guest)
