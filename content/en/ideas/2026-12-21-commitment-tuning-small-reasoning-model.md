---
type: idea
product: Minarai
title: "Minarai: build an in-house reasoning model from answers alone"
keyword: GARL reasoning model business
slug: commitment-tuning-small-reasoning-model
date: 2026-12-21
scale: small
level: Intermediate
description: Google Research's GARL trains reasoning models from question-answer pairs alone. Minarai is a conditional design of an in-house training tool for finance teams.
tags: [GARL, reasoning model, small language model, finance, fine-tuning]
org: Google Research
stack: [GARL (own implementation), Qwen3, Gemma 4, Hugging Face TRL, vLLM, Japanese GPU cloud]
sources:
  - https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/
  - https://arxiv.org/abs/2604.25907
  - https://www.grandviewresearch.com/industry-analysis/small-language-model-market-report
  - https://www.marketsandmarkets.com/PressReleases/small-language-model.asp
  - https://www.idc.com/resource-center/press-releases/%E5%9B%BD%E5%86%85ai%E3%82%B7%E3%82%B9%E3%83%86%E3%83%A0%E5%B8%82%E5%A0%B4%E4%BA%88%E6%B8%AC%E3%82%92%E7%99%BA%E8%A1%A8/
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/pdf/n2190000.pdf
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/html/nd112220.html
  - https://venturebeat.com/ai/you-can-now-fine-tune-your-enterprises-own-version-of-openais-o4-mini-reasoning-model-with-reinforcement-learning
  - https://techcrunch.com/2025/06/25/rubrik-acquires-predibase-to-accelerate-adoption-of-ai-agents/?rand=23331
  - https://predibase.com/pricing
  - https://investors.coreweave.com/news/news-details/2025/CoreWeave-to-Acquire-OpenPipe-Leader-in-Reinforcement-Learning/default.aspx
  - https://atmarkit.itmedia.co.jp/ait/articles/2510/23/news048.html
  - https://enterprisezine.jp/news/detail/22706
  - https://github.com/huggingface/trl
  - https://huggingface.co/Qwen/Qwen3-0.6B-Base
  - https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html
analysis: runs/2026-12-21/ideas/analysis/commitment-tuning-garl.md
source_sha: 155ff475c5d1
---

> **Key points**
> - GARL, announced by Google Research on December 4, 2026, trains a reasoning model from "questions and answers" alone, with no annotated reasoning traces.
> - The idea: sell "Minarai," a training tool for closed environments, so that departments at banks, insurers, manufacturers and municipalities can build an in-house small reasoning model from their past decision records.
> - On FinQA with Qwen 3 0.6B at q=0.75, swapping 20% of the answers cost within 3% relative. The base models and the training library are all Apache 2.0. The code is not yet released.

## Research: growing a reasoning model without annotated reasoning

On December 4, 2026, Google Research announced GARL in the blog post "Commitment tuning: Training reasoning models without annotated rationales" (paper: arXiv:2604.25907).

There are two main ways to build a {{reasoning model|an AI model that writes out its intermediate thinking (the reasoning) as text before giving an answer}}. One is {{SFT|supervised training that shows correct text as a model answer and adjusts the model to write the same way}}, which imitates human-written reasoning. The other is {{reinforcement learning|a way of learning in which results are scored and actions that raise the score are made more frequent}}, which uses the correctness of the answer as the reward. GARL connects the two with a single knob q (from 0 to 1) and trains in one stage from input-answer pairs alone.

The experiments used Qwen 3 0.6B, 8B and Gemma 4 E4B on three question-answering datasets, including {{FinQA|a question-answering dataset that asks a model to compute answers from numbers in financial reports}}. With no examples and no prompt engineering, the conventional {{GRPO|a kind of reinforcement learning that has the model solve the same problem many times and strengthens answers that beat the average}} stayed at zero accuracy in all nine combinations. With a suitable q, GARL got out of that state.

### Why this can be a business

Companies hold many "question and answer" records, such as past screening results, but the reason for each answer is usually not recorded.

To grow a model for your own company, you previously had to have people write the rationales or build a {{reward function|a program that decides how many points to give a model's answer}} that grades correctness. With GARL you need neither, and the method tends to hold up when input mistakes get mixed into the records.

## How it works: weighting by how likely the answer is

![From a question-answer pair, through sampling reasoning, computing the answer probability and weighting by q, to a model update](fig:how-it-works)

The input is only a pair of a question x and an answer y. One training step goes in this order.

1. Have the current model write several reasoning traces z for the question x.
2. Estimate the answer probability p, {{marginalized|summing over all intermediate reasoning traces and keeping only the probability of reaching the answer}} over reasoning, from the sampled traces. "Average the answer probability after each trace" is the author's interpretation; the details need checking in the paper itself.
3. Pass p through Tsallis's {{q-logarithm|an ordinary logarithm bent by a knob q; q changes the weight given to low-probability examples}} to get the loss. At q=0 the form is the same as reinforcement learning on correctness. q=1 is the log-likelihood of the answer marginalized over reasoning, and SFT with rationales maximizes a lower bound of this.
4. The gradient is strengthened by p to the power of -q, so hard examples that are rarely answered correctly count for more.

Computing from p to the power of -q (author's calculation), for a hard example with p=0.01 the weight is about 32 times at q=0.75, and 1 time at q=0. The answer probability comes from the model itself, so no external grader is needed.

### What's new

The usual practice was to put SFT before reinforcement learning. With a {{cold start|a state at the start of training in which the model can hardly produce a correct answer}} where accuracy is near 0, the reward stays 0 and learning does not progress.

![The conventional two stages of SFT and reinforcement learning versus GARL's single stage](fig:before-after)

| Point of comparison | Conventional (SFT + GRPO, etc.) | GARL |
|---|---|---|
| Data needed | Reasoning examples or a reward function | Question-answer pairs only |
| Cold start with no examples | Plain GRPO has zero accuracy in every condition | Escaped at q≥0.75 for Qwen 3 0.6B, q=0.85 for 8B, and q=0.5 to 0.75 for Gemma 4 E4B |
| Gap to a tuned GRPO ({{majority vote@16|the accuracy of the answer chosen by majority vote over 16 answers}}) | Baseline | Qwen 0.6B +1.5 to 2.0 pt, Qwen 8B +3.7 to 6.9 pt, Gemma +2.8 to 29.7 pt |
| 20% of answers swapped (FinQA, Qwen 0.6B) | At q=1, {{pass@1|the accuracy when the model answers only once}} fell from 21.9 to 15.6 (29% relative drop) | At q=0.75, every metric dropped within 3% relative |

The figures are from the blog. A large q escapes the cold start sooner but also learns the errors more easily, and a small q does the opposite. **On FinQA with Qwen 3 0.6B, q=0.75 dropped within 3% relative even with 20% wrong answers mixed in**.

One concern is that the robustness experiment used one dataset, one model and two values of q (only some results with three seeds), and many of the other results are single runs. The q that escapes also varies with the model and data, and the blog notes that the boundary depends on a fixed training budget. The effort of choosing q on validation data remains.

### Tech stack

| Layer | What to use |
|---|---|
| Base model | Qwen3 0.6B to 8B, Gemma 4 E4B and others (both Apache 2.0). Japanese-made small models are also candidates for Japanese |
| Training | The GARL loss implemented in-house on PyTorch and TRL (Apache-2.0), {{LoRA|a method that trains only small added parts instead of the whole model to reduce computation}} |
| Sampling | {{vLLM|an open-source inference engine that generates text from language models quickly}} |
| Compute | Training on 1 to 8 GPUs (A100, H100, L40S); inference on 1 GPU or a CPU |
| Data and operations | Question-answer pairs, matching rules, masking, pass@k evaluation, audit logs |

## Market: small language models and AI systems in Japan

The market for small language models ({{SLM|a language model with fewer parameters that is easier to run on local servers or devices}}) differs widely between research firms.

| Survey | Scope | Figures |
|---|---|---|
| Grand View Research | Global SLM (segmented by technology, deployment and application) | 2023: USD 7.8 billion to 2030: USD 20.7 billion (CAGR 15.1%) |
| MarketsandMarkets | Global SLM (segments include training and fine-tuning services and custom model development services) | USD 0.93 billion to USD 5.45 billion (CAGR 28.7%; base years are mixed, 2024 to 2030 and 2025 to 2032) |
| IDC Japan | AI systems in Japan (spending, including non-generative AI) | 2024: JPY 1,341.2 billion to 2029: JPY 4,187.3 billion (CAGR 25.6%) |

The two SLM figures differ by about 8 times (a ratio between numbers with different base years). The difference in segmentation is the likely cause, but this cannot be stated for certain. IDC Japan's figure also appears in the white paper on information and communications by Japan's Ministry of Internal Affairs and Communications (Reiwa 7 edition). In the white paper, the share of Japanese companies that plan to use generative AI rose from 49.7% in fiscal 2024 (Reiwa 7 edition) to 68.9% in fiscal 2025 (Reiwa 8 edition). The top concern about adoption is "we don't know how to use it effectively" (Reiwa 7 edition).

The target is departments that hold "question and answer" records without rationales, whose data is confidential and cannot go to the cloud, and whose work has short answers that can be checked (numerical calculation, classification, approve/deny decisions). The entry point is finance, close to FinQA, followed by insurance claims assessment, defect classification in manufacturing, and municipal counter decisions. No survey of the size of this range was found, so no figure is given.

### Competitors and implementations

| Company / service | What it does | What differs when using this research |
|---|---|---|
| OpenAI Reinforcement Fine-Tuning | Tunes o4-mini with reinforcement learning. USD 100 per training hour, a grader is required (May 2025) | Data leaves the premises and the weights are not kept. GARL needs no grader and can stay in-house |
| Predibase (acquired by Rubrik in June 2025) | Tuning and inference platform, GRPO also offered. Inference from USD 2.60/hour on one A10G | GRPO needs reward design and can stall at a cold start |
| OpenPipe (acquired by CoreWeave in September 2025) | Reinforcement learning platform for agents | Decision models for closed environments are not its focus |
| NTT tsuzumi 2 | 30B, for on-premises use (available since October 2025) | For large projects. With GARL a small department can build a 0.6B to 8B model |
| ELYZA Works | Business AI app builder, from JPY 980 per month | An application layer, a candidate integration partner |
| Hugging Face TRL | Training components for SFT, GRPO and more (free) | Needs skilled staff. We take on choosing q and evaluation as well |

The weakness is that it is a loss-function technique, so anyone can implement it. The core of differentiation is the combination of preparing Japanese business data, closed environments and operations support.

## Business model: from PoC to a monthly retraining fee

The models are Predibase's quoted VPC deployment, OpenAI RFT's training-hour billing and tsuzumi 2's on-premises offering. The payer is the customer's digital transformation (DX) department or business unit, and all prices are provisional.

| Plan | What it includes | Provisional price |
|---|---|---|
| Reproduction {{PoC|a verification that tries a small scope to see whether it works before full adoption}} | Data preparation for one task, q search, comparison with conventional methods | JPY 3 million per project |
| Training tool, annual | Admin console and training engine installed in the customer's environment | JPY 6 million per year |
| Retraining and maintenance | Quarterly retraining, evaluation, audit log checks | JPY 300,000 per month |

The launch order is (1) reproduction on public data and a check in Japanese, (2) two or three PoCs in finance or insurance, (3) automating the q search and turning it into a tool, and (4) monthly contracts for retraining and inference. Early on there will be a lot of contract work and gross margins will be low.

## Product: what is inside Minarai

### Users and scenes

The imagined user is an investigator in the credit review department of a regional bank. They calculate financial ratios from financial statements and make a first-pass "needs checking?" decision every day, but the rationale column of the decision table is almost empty.

| When | What the investigator does | What happens in Minarai |
|---|---|---|
| Week 1 | Imports the decision table as CSV | Column mapping, masking, splitting out validation data |
| Week 2 | Waits | Trains overnight at q=0.5, 0.75 and 0.85 and records whether each escapes the cold start |
| Week 3 | Reads the comparison report and chooses q | Deploys the chosen model to an internal inference server |
| Week 4 onward | Opens a case in the approval system | A first-pass decision with reasoning appears, and the investigator confirms it |

### Key features

| Feature | What it does | Technology used |
|---|---|---|
| Data import | Assigns CSV columns to questions and answers, and hides personal information | Column inference, masking |
| Label-noise test | Swaps some of the answers and shows how each q degrades | The procedure of the blog's 20% swap experiment |
| q search and comparison | Trains in parallel at candidate q values and also compares with conventional GRPO | The GARL loss, TRL, vLLM, pass@k |
| Decision API | Returns the answer and reasoning to in-house systems | In-house inference server |
| Audit log | Records which model version answered how | Version control, log storage |

![An example admin screen showing training results for each candidate q next to the label-noise test results](fig:screen)

### System architecture

![A configuration with the training engine and inference server inside the customer network, and no data sent outside](fig:architecture)

The admin console, training engine and inference server sit on the customer's GPU servers or a private cloud in Japan, and only base models and updates come in from outside.

### Delivery format

The main offering is a combination of a web admin console and a training engine placed on the customer's GPU servers. Next comes a decision API to embed in approval, underwriting and inquiry systems. A small version for devices is postponed because its performance is untested.

### Applications and adoption

| Application | What it covers | Basis |
|---|---|---|
| Numerical calculation in finance | Tasks where the answer is a single number that can be checked, such as financial ratios from statements | The validation data FinQA is financial numerical reasoning (blog) |
| In-house question answering | First-line answers that span regulations and procedure manuals | The validation data HotPotQA and MuSiQue are question answering across multiple documents (blog) |

Both follow the property that training works if you have correct answers that are short and whose correctness can be decided by matching rules. Classification and approve/deny decisions, such as insurance payment decisions or factory defect classification, are hypotheses not yet verified in the paper.

Existing products can adopt it by adding "training without a reward function" to a fine-tuning platform, or a decision feature to an inquiry SaaS.

To try it by hand, take TRL, which includes Qwen3-0.6B-Base and GRPOTrainer, as the base and write the loss from the paper. Using FinQA lets you compare with the blog's figures.

In the world of technical innovation, this is research in the direction of growing a reasoning model from the correct-answer data you already hold, with neither example reasoning nor a grader.

### MVP and build order

For the first 3 to 6 months, build with two or three engineers and rented cloud GPU time. The estimate in the review memo is on the order of several million to tens of millions of yen.

| In | Out |
|---|---|
| In-house GARL implementation and reproduction on FinQA | Lightweighting for devices |
| CSV import, masking, q search, comparison report | Custom integration with approval systems, automatic retraining |
| A decision API for one task | Permission management across multiple departments |

Spend the first month on reproduction only, and consider withdrawing if "plain GRPO gets 0 and GARL escapes" does not show up. Approach the DX departments of regional banks and insurers directly for the first customers, and once two PoCs pass, look for system integrators (SIers) and telecom-affiliated sales partners.

## Validation: a conditional go

| Item | Verdict | Reason |
|---|---|---|
| Strength of the customer's problem | △ | 68.9% of companies plan to use generative AI. No statistic names the lack of rationales as a problem, so confirm in a PoC |
| Market size and growth | ○ | AI systems in Japan grow at a CAGR of 25.6% (IDC Japan), SLMs at 15.1 to 28.7% |
| Competition and differentiation | △ | Room in the combination of answer pairs only, closed environments and Japanese support. The method is easy to copy |
| Technology Readiness Level | △ | Roughly level 3 to 4 (laboratory demonstration). Only three public QA datasets and three models, and the code is not released |
| Funding and time needed | ○ | With small models and open source, it can start in a few months with rented GPU time (amounts are estimates) |
| Regulation and legal | △ | Needs sorting out the purpose of use and outsourcing under Japan's Act on the Protection of Personal Information, and compliance with industry security standards |
| Intellectual property and licenses | △ | Qwen3, Gemma 4 and TRL are Apache 2.0. GARL is an in-house implementation, and whether Google has filed patents is unconfirmed |
| Sales channels | △ | Start with direct-sales PoCs. Whether it can join resale through SIers or telecom partners is the condition |
| Profitability (unit price, continuity) | △ | There are examples of hourly billing and inference hosting. Early on there is a lot of contract work |
| Main risks and countermeasures | △ | The three points below |

- Large vendors absorb the method. Put the core of the value in data preparation, evaluation and operations
- It does not work in practice. Make reproduction and a check in Japanese the first gate
- The gain for small models is small (+1.5 to 2.0 pt on Qwen 0.6B). Make 8B-class the main line and limit 0.6B to devices

## Summary

- With two or three machine learning engineers, you can start by reproducing GARL on FinQA with Qwen3-0.6B-Base.
- Once reproduced, compare with conventional methods on public Japanese QA data, and withdraw if no difference appears.
- If a difference appears, offer a one-task PoC to a regional bank or insurer that holds decision records.
- Another idea that starts with a small team is [YomiMemo: a Chronos-3 demand forecast that a manager's note can adjust](/ideas/chronos-3-demand-forecast-saas).

## References

- [Google Research Blog: Commitment tuning](https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/)
- [arXiv:2604.25907](https://arxiv.org/abs/2604.25907)
- [Grand View Research: SLM market](https://www.grandviewresearch.com/industry-analysis/small-language-model-market-report)
- [MarketsandMarkets: SLM market](https://www.marketsandmarkets.com/PressReleases/small-language-model.asp)
- [IDC Japan: AI systems market forecast in Japan (Japanese)](https://www.idc.com/resource-center/press-releases/%E5%9B%BD%E5%86%85ai%E3%82%B7%E3%82%B9%E3%83%86%E3%83%A0%E5%B8%82%E5%A0%B4%E4%BA%88%E6%B8%AC%E3%82%92%E7%99%BA%E8%A1%A8/)
- [MIC White Paper on Information and Communications, Reiwa 7 edition, PDF (Japanese)](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/pdf/n2190000.pdf)
- [MIC White Paper on Information and Communications, Reiwa 8 edition (Japanese)](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121110.html)
- [MIC White Paper on Information and Communications, Reiwa 7 edition (Japanese)](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r07/html/nd112220.html)
- [VentureBeat: RFT for o4-mini](https://venturebeat.com/ai/you-can-now-fine-tune-your-enterprises-own-version-of-openais-o4-mini-reasoning-model-with-reinforcement-learning)
- [TechCrunch: Rubrik acquires Predibase](https://techcrunch.com/2025/06/25/rubrik-acquires-predibase-to-accelerate-adoption-of-ai-agents/?rand=23331)
- [Predibase Pricing](https://predibase.com/pricing)
- [CoreWeave: acquisition of OpenPipe](https://investors.coreweave.com/news/news-details/2025/CoreWeave-to-Acquire-OpenPipe-Leader-in-Reinforcement-Learning/default.aspx)
- [@IT: tsuzumi 2 (Japanese)](https://atmarkit.itmedia.co.jp/ait/articles/2510/23/news048.html)
- [EnterpriseZine: ELYZA Works (Japanese)](https://enterprisezine.jp/news/detail/22706)
- [Hugging Face TRL](https://github.com/huggingface/trl)
- [Qwen3-0.6B-Base](https://huggingface.co/Qwen/Qwen3-0.6B-Base)
- [Google Open Source Blog: Gemma 4 and Apache 2.0](https://opensource.googleblog.com/2026/03/gemma-4-expanding-the-gemmaverse-with-apache-20.html)
