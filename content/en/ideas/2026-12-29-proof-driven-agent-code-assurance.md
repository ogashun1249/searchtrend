---
type: idea
product: Urazuke
title: "Urazuke: a PDD Kit formal verification business for AI code"
keyword: PDD Kit formal verification business
slug: proof-driven-agent-code-assurance
date: 2026-12-29
scale: small
level: Intermediate
description: Urazuke is a service design that proves AI-written login, permission and billing code with PDD Kit. No proof yet that anyone will pay; a paid trial comes first.
tags: [formal verification, PDD Kit, AI coding, contract development, security]
org: Microsoft Research / GitHub Next
stack: [PDD Kit, LemmaScript, Verus, Gobra, Claude Code, GitHub Actions]
sources:
  - https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/
  - https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md
  - https://raw.githubusercontent.com/githubnext/pdd-kit/main/packages/core/docs/proof-backends.md
  - https://raw.githubusercontent.com/githubnext/pdd-kit/main/research/verification-scope.md
  - https://raw.githubusercontent.com/midspiral/LemmaScript/HEAD/README.md
  - https://raw.githubusercontent.com/midspiral/node-casbin-lemmascript/lemmascript/README_LemmaScript.md
  - https://raw.githubusercontent.com/midspiral/hono-lemmascript/lemmascript/README_LemmaScript.md
  - https://arxiv.org/html/2509.22908
  - https://atmarkit.itmedia.co.jp/ait/articles/2606/16/news041.html
  - https://atmarkit.itmedia.co.jp/ait/articles/2603/25/news052.html
  - https://www.ipa.go.jp/jinzai/ics/core_human_resource/final_project/2025/tbl5kb000000ag23-att/tbl5kb000000ag9u.pdf
  - https://it.impress.co.jp/articles/-/29417
  - https://response.jp/release/dreamnews/20260824/305909.html
  - https://www.certora.com/pricing
  - https://www.certora.com/services/formal-verification
  - https://it-trend.jp/security_assessment_service/article/61-7052
  - https://glonce.com/truth-harmonic-and-rivals-bet-ai-can-make/
  - https://kiro.dev/docs/specs/correctness/
  - https://siliconangle.com/2026/03/12/verifiable-ai-startup-axiom-raises-200m-prove-ai-generated-code-safe/
  - https://unite.ai/and-truth-raises-70m-seed-to-build-universal-verification-machine-for-code
  - https://www.formaltech.co.jp/
analysis: runs/2026-12-29/ideas/analysis/pdd-kit-proof-driven-development.md
source_sha: 780f9b0c4a17
---

> **Key points**
> - PDD Kit, introduced by Microsoft Research on November 5, 2026, uses mathematical proof to check that AI-written code obeys rules a human has approved.
> - The idea: sell development companies in Japan "Urazuke," a contract service that proves one login, permission or billing function at a time, delivers it, and then maintains the proof.
> - The tool is already free, so a few people can start. But there is no evidence that any customer will pay, and confirming it with a paid trial is a condition.

## Research: PDD Kit, which proves AI-written code

PDD Kit is a tool from Microsoft Research and GitHub Next. It is built into a {{coding agent|an AI that writes, fixes and tests code at a person's instruction}}, and an official blog post on November 5, 2026 showed examples of its use.

At its center is {{formal verification|a way of confirming with mathematical proof that a program obeys set rules}}. The {{README|the document in which a tool's author explains how to use it and what its limits are}} explains with the example "free shipping on orders of $50 or more." The tests at $49.99 and $50.01 pass, yet there is an error that charges shipping at exactly $50. A test looks only at chosen examples, while a proof covers every input in scope. Proof tools existed before; what is new is that everything from confirming the wording to the report is one procedure.

### How far the evidence goes

| Case | What it showed | What remains unknown |
|---|---|---|
| PDD Kit blog | Proved the login handling in a sample app (a pet shop) of about 5,000 lines of Rust | Only one feature of the developer's own sample app. No comparison with review or tests alone |
| LemmaScript's node-casbin | Proved a public permission-check component, and the 217 existing tests still passed | A case by the developer of another tool, not a customer project |
| Vericoding (September 2025) | The share of cases where AI wrote code with proofs ranged from 27% to 82% depending on the language | The rules were given from the start; turning human intent into rules was not measured |

**In the scope searched, the only published case of an app feature proved with PDD Kit was the login handling of a sample app, and no comparative experiment was found**. There is not yet a number such as "review time falls by this much" to tell a customer.

This demonstration assumes six parts without proving them, including database access, password matching and reading the clock. The developers also write that proofs still take effort. This affects the profitability of contract work.

As of the November blog post, only Rust was listed as a supported language. TypeScript appears in the support table of the current README, but no published case was found of proving TypeScript business code with PDD Kit. The first product targets TypeScript, so we would confirm it with our own sample.

### Why this can be a business

In a survey in Japan reported by @IT (a Japanese IT news site) in June 2026, about 90% of 277 people with review experience felt the burden had grown, and about 80% of 322 people had fixed bugs or outages caused by AI-generated code.

A guide from a human resource development program (2025) of IPA (Japan's Information-technology Promotion Agency) says that complex authentication and permission problems are "hard to detect automatically," and manual assessment is indispensable. A procedure that proves human-approved rules fits here. However, the survey above did not ask whether people want to buy formal verification.

## How it works: from rules in words to proofs of code

![Flow from a person's description to rules, then approval, proof and CI checks, ending in a four-category report](fig:how-it-works)

1. The input is the target code and a description in everyday words, such as "you cannot approve an invoice you issued yourself."
2. The agent reads the code and tests and asks the person about points that are not decided.
3. It turns the answers into a {{formal specification|the rules a program must obey, written as logical expressions with no ambiguity}}. In TypeScript, they are written above a function as comments beginning with `//@`.
4. If the proof still passes after a bug is deliberately inserted, the rules are too loose. The rules are checked this way too, and a person approves them.
5. A {{verifier|a program that reads the code and rules and checks by logic whether there is any case in which a rule is broken}} proves them. For TypeScript, {{LemmaScript|a tool that checks annotated TypeScript by translating it into a language for proofs}} translates into {{Lean|a language for writing mathematical proofs whose correctness a computer can check}}; for Rust, {{Verus|a tool that adds rules to Rust code and proves that they are obeyed}}, and for Go, Gobra examines the code as it is.
6. The output is code with proofs and a report. If the check is added to {{CI|a mechanism that automatically runs checks and tests every time code changes}}, it stops a later change that breaks a rule.

The report has four categories: proved, tested, trusted as an assumption, and out of scope. It also shows what has not been proved.

### What's new

Proof over all inputs is possible with conventional formal verification too. What is new in PDD Kit is that confirming the wording, checking the rules, proving and reporting are one procedure. The figure and table below compare it with testing.

![The difference between tests that check only examples and PDD Kit, which checks approved rules over all inputs](fig:before-after)

| Point of comparison | Tests and visual review | PDD Kit |
|---|---|---|
| Range checked | Only chosen examples | All inputs the rule covers |
| What people read | The changed code | Rules and assumptions explained in everyday words |
| Later changes | Errors that the examples miss get through | If a rule is broken, the proof in CI fails |
| Remaining weakness | Gaps in the examples | Errors and gaps in the rules themselves |

The README also states that a proof guarantees only the approved rules.

Some code cannot be proved. Even in PDD Kit's own TypeScript, the verifier rejects the entry file, and only the decision rules are split out into a separate file.

### Tech stack

| Layer | What to use |
|---|---|
| Procedure and tool | PDD Kit ({{MIT License|terms for open software that may be used freely, including commercially, as long as the copyright notice and the like are kept}}, with a pinned version) |
| Proof | LemmaScript (TypeScript), Verus (Rust), Gobra (Go), Pulse (C#) |
| Agent | Claude Code, Codex, Copilot CLI and others |
| Automated checks | {{GitHub Actions|a CI service that automatically runs checks and tests on GitHub}} |
| Data | Records of rules, assumptions and approvers. The execution environment is separated per customer |

Python cannot be proved and is treated as "trusted as an assumption," confirmed by tests. Java is not in the support table.

## Market: the neighboring markets are large, but there is no figure for the target

| Source | Scope | Figures |
|---|---|---|
| Yano Research Institute | Cybersecurity in Japan (products and services) | 1,947.1 billion yen in fiscal 2025; 2,122.0 billion yen forecast for fiscal 2026 |
| IMARC | Automated testing in Japan | $1.7 billion in 2025; $5.1 billion forecast for 2034 (12.92% a year on average) |

The scopes differ, so they cannot be added. No market size was found for formal verification of web apps alone.

The first customers are contract development companies and {{SaaS|software used over the internet, for a monthly fee or the like}} companies that (1) develop in TypeScript, Rust, Go or C#, (2) have AI write code, and (3) face a problem of accountability to business partners if permission or billing calculations are wrong.

Java ranked first, at 18.67% of freelance projects on one job site (February 2026, @IT), but this segment cannot be served for now.

### Competitors and implementations

| Company or service | What it does | What differs when this research is used |
|---|---|---|
| PDD Kit (original) | A free tool. A research prototype with no promise on response time to questions | Takes on interviews in Japanese, carving out the target and maintaining the proofs |
| Kiro (AWS) | Generates many inputs from rules and tests them. Its official documentation states that it is not formal verification | Proves all inputs of the target function |
| Certora | Paid formal verification. The listed examples are mainly {{smart contracts|contract programs that run automatically on a blockchain under set conditions}} | Narrows to business web apps in Japan |
| Axiom, &Truth | Developing a platform for AI that verifies. Raised $200 million and $70 million respectively | Does not compete on the platform; supports adoption. A strong competitor in the future |
| Formal Tech (Japan) | Contract work and training in {{model checking|a method that models a design and has a machine exhaustively examine the states that can occur}} | Maintains proofs of the shipped code itself in CI |

A search found no proof support aimed at business web apps in Japan, but it cannot be said that there is none.

## Business model: from verifying one function to a maintenance contract

There are two references. At Certora, expert verification is quoted individually, and the enterprise plan of its product starts at $3,000 a month (official price list). Manual assessment of web apps in Japan is said to run about 200,000 to 1,000,000 yen for 10 to 20 screens (ITtrend, a Japanese comparison site). The payer is a development company or a SaaS company. The prices below are provisional and have not been checked with customers.

| Plan | Contents | Provisional price |
|---|---|---|
| Paid trial | Interview, rules, proof and report for one function | 400,000 yen each |
| Verification of one function | The trial contents plus carving out the target and adding it to CI | 800,000 yen each |
| Maintenance contract | Isolating the cause when a proof fails; updating the verifier version | 100,000 yen a month |

How many person-days one job takes has not been measured yet. Whether 400,000 yen or 800,000 yen avoids a loss will be checked by recording the hours in the paid trial. The first jobs are mostly human work with low gross margin, and profit depends on whether rules about permissions, billing and state transitions can be made into templates and reused in the next job.

The biggest worry is willingness to pay. According to an article summarizing Wired's reporting, companies rarely pay money for formal verification, because the cost does not match the risk and development slows down (the original article has not been checked).

So the steps are (1) publish a sample of permission checks, (2) record in a paid trial the hours, the problems found and whether the customer could read the rules, (3) move on to a maintenance contract, and (4) turn only the repeated work into a product.

## Product: what Urazuke consists of

### Users and scenes

The assumed user is the technical lead of a contract development company with 15 employees. They build an invoice approval system in TypeScript, and AI writes much of the code. The client asks, "Couldn't someone approve another person's invoice?"

| When | What the technical lead does | What happens in Urazuke |
|---|---|---|
| Day 1 | Names one function that decides whether approval is allowed | Judges whether it is in a provable form or needs to be carved out |
| Day 3 | Answers questions such as "Can a deputy approver approve their own request?" | Turns answers into rules and checks them by deliberately inserting bugs |
| Day 5 | Reads the list of rules and approves it together with the client's contact | The verifier proves them. On failure, the code or a rule is fixed |
| Day 10 | Merges a {{pull request|a request to have code changes reviewed before they are merged}} with proofs | The check is added to CI and the four-category report arrives |
| Following months | Has AI add features as usual | If a rule is broken, it stops before merging and word of the cause arrives |

The number of days is an assumption, not a track record.

### Main features

| Feature | What it does | Technology used |
|---|---|---|
| Target diagnosis | Choosing a function shows whether it can be proved or only tested | PDD Kit's command for checking against the verifier |
| Rule confirmation sheet | Approve rules by answering yes or no to questions in Japanese | Agent, record of approvers |
| Rule check | See whether the proof fails on deliberately broken code | PDD Kit's check command |
| Changes with proofs | A change proposal containing rules and proofs arrives on GitHub | LemmaScript, Verus, Gobra |
| Failure triage | Reports in Japanese whether a proof failure is a specification change or a bug | GitHub Actions, confirmation by staff |
| Report on the scope of guarantees | Turns the four categories and assumptions into a document that can be handed to the client | Report template |

![Example report screen listing proved, tested, assumed and out-of-scope for each invoice approval rule](fig:screen)

### System architecture

![Architecture that passes a carved-out function and required types and tests from the customer's GitHub to a dedicated environment for proof, returning a change proposal and a report](fig:architecture)

Only the target function and the types and tests it needs are taken from the customer's {{repository|the place that stores code and its change history together}} into a per-customer execution environment. Code in this scope is also sent to an external AI, so prior consent is required. The proof check runs in the customer's CI.

### Delivery form

It is contract work on GitHub, and the deliverables are change proposals, CI settings and a report in Japanese.

### Applications and adoption

| Application | Contents | Basis |
|---|---|---|
| Web defense components | Prove that source address restrictions and {{Cookie|small data stored in a browser to remember things such as login state}} handling cannot be bypassed | LemmaScript's hono case. It targets published flaws; the ability to find unknown bugs was not measured |
| Price calculation | Prevent errors at the boundaries of discounts and shipping | The example in PDD Kit's README |

It can be added to existing development as a required CI check. A vulnerability assessment company can add proof of permissions to manual assessment.

To try it yourself, install it following the README and ask the agent to "Verify my codebase." This time only public materials were read; the author did not run it.

Globally, it is one of the attempts to move the checking of AI code from reading every line to deciding the rules.

### MVP and development order

The first 3 to 6 months assume two developers and one person who also handles sales. The main cost is securing people who know verification. The period and headcount are the author's assumptions, not estimates with a source. They will be revised after measuring the hours taken to make the sample.

| Included | Not included |
|---|---|
| Only TypeScript permission checks | Java and Python; proof of a whole app |
| Confirmation sheet, report template, CI integration | Screens for reports and approval (documents are handed over at first) |

In the first two months, publish a permission check sample and report. Find the first customers by showing the sample to contract development companies that write about AI development and to vulnerability assessment companies.

Next, add support for Rust and Go (for Go, only packages with no external dependencies).

## Validation: a conditional go

| Item | Rating | Reason |
|---|---|---|
| Strength of customer problem | ○ | About 90% feel the review burden has grown. Demand for formal verification was not asked |
| Market size and growth | △ | Neighboring markets are forecast to grow. No figure for formal verification alone |
| Competition and differentiation | △ | Large overseas players target other areas. The better the free tool gets, the smaller the gap |
| Technology maturity | △ | A research prototype. LemmaScript is also at the Tech Preview stage |
| Required funds and time | ○ | No special equipment or model training is needed; a few people can start |
| Regulation and legal | △ | Consent to send code to an external AI, and a contract on the scope of "proved" and on liability, are needed. No expert review yet |
| IP and licensing | ○ | PDD Kit is MIT. Terms of each verifier need checking, and patents were not examined |
| Sales channels | △ | Partnerships with contract development and assessment companies are candidates. No evidence of purchases |
| Profitability (price and continuity) | △ | There are reference prices, but willingness to pay is unconfirmed |
| Main risks and countermeasures | △ | The three points below |

- A wrong rule gets proved. The technical lead and the client both approve, and the report always states the assumptions
- The original project offers support in Japanese too. Put the value in rule templates and interviews about the business, and quit if the difference disappears
- It cannot be used for Java and Python. Narrow to one function in a supported language, and state unproved parts in the report

The conditions for quitting are when no company buys the paid trial, and when agreeing on rules takes more effort than manual assessment.

## Summary

- Anyone who has written permission checks in TypeScript can start by proving one function with PDD Kit and recording the time it took.
- Next, show the report to a development company and ask, "Would you order this for a fee?" A reply that they would try it if free does not count as demand.

## References

- [Microsoft Research Blog: PDD Kit](https://www.microsoft.com/en-us/research/blog/formally-verifying-agent-written-full-stack-web-apps-with-pdd-kit/)
- [PDD Kit README](https://raw.githubusercontent.com/githubnext/pdd-kit/main/README.md)
- [PDD Kit supported languages and verifiers](https://raw.githubusercontent.com/githubnext/pdd-kit/main/packages/core/docs/proof-backends.md)
- [Verification scope of PDD Kit itself](https://raw.githubusercontent.com/githubnext/pdd-kit/main/research/verification-scope.md)
- [LemmaScript](https://raw.githubusercontent.com/midspiral/LemmaScript/HEAD/README.md)
- [Verification of node-casbin](https://raw.githubusercontent.com/midspiral/node-casbin-lemmascript/lemmascript/README_LemmaScript.md)
- [Verification of hono](https://raw.githubusercontent.com/midspiral/hono-lemmascript/lemmascript/README_LemmaScript.md)
- [Vericoding benchmark](https://arxiv.org/html/2509.22908)
- [@IT: survey on reviewing AI-generated code (Japanese)](https://atmarkit.itmedia.co.jp/ait/articles/2606/16/news041.html)
- [@IT: share of projects by language (Japanese)](https://atmarkit.itmedia.co.jp/ait/articles/2603/25/news052.html)
- [IPA human resource development program guide (Japanese)](https://www.ipa.go.jp/jinzai/ics/core_human_resource/final_project/2025/tbl5kb000000ag23-att/tbl5kb000000ag9u.pdf)
- [IT Leaders: security market in Japan (Japanese)](https://it.impress.co.jp/articles/-/29417)
- [IMARC: automated testing market in Japan (Japanese)](https://response.jp/release/dreamnews/20260824/305909.html)
- [Certora pricing](https://www.certora.com/pricing)
- [Certora formal verification](https://www.certora.com/services/formal-verification)
- [ITtrend: assessment costs (Japanese)](https://it-trend.jp/security_assessment_service/article/61-7052)
- [Summary of Wired's reporting](https://glonce.com/truth-harmonic-and-rivals-bet-ai-can-make/)
- [Kiro: correctness](https://kiro.dev/docs/specs/correctness/)
- [SiliconANGLE: Axiom](https://siliconangle.com/2026/03/12/verifiable-ai-startup-axiom-raises-200m-prove-ai-generated-code-safe/)
- [Unite.AI: &Truth](https://unite.ai/and-truth-raises-70m-seed-to-build-universal-verification-machine-for-code)
- [Formal Tech (Japanese)](https://www.formaltech.co.jp/)
