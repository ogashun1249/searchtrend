---
type: idea
product: YomiMemo
title: "YomiMemo: a Chronos-3 demand forecast that a manager's note can adjust"
keyword: Chronos-3 demand forecasting business
slug: chronos-3-demand-forecast-saas
date: 2026-12-15
scale: small
level: Intermediate
description: Amazon's Chronos-3 adjusts forecasts from text. YomiMemo is a conditional SaaS design where a manager's note changes prep and order guides for small shops.
tags: [Chronos-3, demand forecasting, time-series foundation models, restaurants, retail]
org: Amazon Science
stack: [Chronos-3, Qwen3-Embedding-0.6B, Amazon Bedrock (Claude), chronos-forecasting, AWS, Shopify API]
sources:
  - https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language
  - https://huggingface.co/amazon/chronos-3
  - https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/README.md
  - https://letsdatascience.com/blog/amazon-chronos-3-plain-english-forecasts-run-through-bedrock
  - https://www.marktechpost.com/2026/12/05/amazon-chronos-3-time-series-foundation-model/
  - https://www.mordorintelligence.com/industry-reports/demand-planning-solutions-market
  - https://www.grandviewresearch.com/press-release/global-demand-planning-solutions-market
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/text/nd219100.txt
  - https://www.stat.go.jp/data/e-census/2024/pdf/kekka_k.pdf
  - https://thebridge.jp/2026/02/goals-raises-1-billion-yen-in-debt-financing-for-hanzo-expansion
  - https://www.softbank.jp/biz/services/analytics/sakimiru/
  - https://boxil.jp/mag/a12367/
  - https://www.prediko.io/pricing
  - https://apps.shopify.com/prediko?locale=en
  - https://pulse2.com/nixtla-16-million-raised-for-time-series-intelligence-platform
  - https://www.nixtla.io/docs/introduction/timegpt_subscription_plans.md
  - https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/
  - https://www.salesforce.com/blog/moiraiagent/
  - https://aws.amazon.com/blogs/machine-learning/transition-your-amazon-forecast-usage-to-amazon-sagemaker-canvas
analysis: runs/2026-12-15/ideas/analysis/chronos3-text-steered-forecast.md
source_sha: 9b1c10e4a166
---

> **Key points**
> - Chronos-3, announced by Amazon Science on December 4, 2026, is a model that can adjust time-series forecasts with text such as "festival nearby".
> - The idea is YomiMemo, a monthly SaaS for restaurants, shops and e-commerce with a few to a few dozen locations, where a manager's note changes the prep and order guides.
> - The weights are Apache 2.0, and by the publisher's estimate text-steered forecasting costs about $27 per 1,000 forecasts. Whether it works with Japanese notes is unconfirmed.

## Research: Chronos-3 adjusts forecasts with text

Chronos-3 is a {{foundation model|An AI model pre-trained on huge amounts of data that works for many tasks with little or no extra training}} for {{time series|Numbers arranged in time order, such as daily sales}}, announced by Amazon Science in the December 4, 2026 blog post "Introducing Chronos-3: Steering forecasts with natural language". Besides past values, you can feed in context such as holidays or new stores as text.

According to the publisher, adding text context cut forecast error by about 30% on average on a new {{benchmark|A shared set of problems and scoring rules for comparing performance}} called fev-text. A component that outputs period totals directly was also added. All figures are self-reported; within our research we found no paper or independent verification.

### Why this can become a business

Forecasts for small shops often miss because of things that show up in neither weather nor booking data: roadwork nearby, festivals, remodels. In existing products, people fix the numbers by hand afterwards. With Chronos-3, a sentence written by the manager becomes forecast input as-is.

It is also cheap. In the publisher's comparison, limiting the {{LLM|A large language model trained on huge amounts of text that can read and write}} to a translator role costs about 98% less than having it correct the forecast.

## How it works: from a number series and a note to one forecast

![How a manager's note and sales history pass through a translator LLM, a text encoder and Chronos-3 to become a forecast](fig:how-it-works)

The inputs are a series of numbers, such as past units sold, and a free-form note such as "festival nearby from 12/20". Based on public information, processing goes like this.

1. A translator LLM rewrites the note into a fixed-format sentence. The official one is BedrockTranslator, which calls Claude on Amazon Bedrock.
2. A {{text encoder|A model that turns text into a list of numbers (a vector) that represents its meaning}} turns the sentence into an {{embedding|A list of numbers representing the meaning of text, so it can be compared and computed}}. It uses Qwen3-Embedding-0.6B (about 1.2GB, downloaded on first use), which is {{frozen|Used as-is, with its internal numbers not changed during training}}.
3. A small {{projection|A calculation that converts a list of numbers into another length or shape}} turns the embedding of one sentence into one token. This is a {{prefix token|A unit of data added at the start of the model input to carry context}} placed before the tokens of the number series.
4. Time steps the sentence refers to (12/20 onward for "from 12/20") get a binary {{event flag|A marker that says with 1 or 0 whether something happens at that time}}.
5. Every layer of Chronos-3 attends to the prefix token together with the past values and outputs future values.
6. An {{aggregation layer|An output component that gives the total, max and min for any period directly, without adding daily forecasts}} outputs values such as "total for the next 7 days".

There are five model sizes, and Base (473M) and larger need a {{GPU|A processor that runs huge numbers of calculations in parallel}}. Text steering calls the translator, so AWS credentials are required. Training used template sentences built from synthetic events. This much is published in the HF model card and the publisher's blog.

### What's new

Google's TimesFM-3 supports numeric {{covariates|Other numeric data fed in alongside the target because it may affect it}} whose future values are known, such as promotions or weather. But context like "remodel halves the seats" still had to be turned into numbers by a person.

![Conventional forecasting (numbers only, fixed by hand when wrong) vs Chronos-3 (the note is part of the input)](fig:before-after)

| Point | Before | Chronos-3 (self-reported by the publisher) |
|---|---|---|
| Information you can feed in | Numbers and numeric covariates | Numbers and free text |
| Effect of adding text | None | About 30% lower error on average on fev-text. New supermarket 79% lower, electricity 53% lower, cloud migration 92% lower |
| Period totals | Add up daily forecasts | Output directly by the aggregation layer. Up to 30% lower error on fev-bench |

The publisher also compared three ways to bring text context into forecasts with an LLM. All use Opus 5.5 as the LLM, and this is a separate comparison from the "Before" column above (numbers only, fixed by a person).

| Point | Translator (Chronos-3) | Revision | Direct |
|---|---|---|---|
| The LLM's job | Only rewrites the note into a fixed-format sentence | Corrects Chronos-3's forecast | Outputs the forecast values itself |
| Cost (1,000 forecasts) | About $27 (incl. translator) | About $1,120 | Not stated in the source |
| Speed | About 12x faster than revision | Baseline | Not stated in the source |
| {{Skill score|A score of how much smaller the probabilistic forecast error (quantile loss) is than a baseline. Higher is better}} | 59.1 | 62.1 | 61.7 |

The cost gap comes from giving the LLM only the job of cleaning up text and leaving numeric forecasting to a dedicated model. Accuracy is slightly lower than the revision approach.

### Tech stack

| Layer | What to use |
|---|---|
| Forecast model | Chronos-3 (Small to Base) |
| Text encoder | Qwen3-Embedding-0.6B |
| Translator LLM | Claude on Bedrock (BedrockTranslator). Build your own for other LLMs |
| Libraries | chronos-forecasting[text] 3.0 or later, pandas |
| Infrastructure | AWS. Nightly {{batch processing|Collecting data and processing it all at once at a set time}} |
| Data | POS and cart sales history, calendar, weather (optional), user notes |
| Integrations | Shopify API, Japanese POS APIs or CSV |

## Market: demand planning grows in the low teens per year

| Study | Figures | Scope |
|---|---|---|
| Mordor Intelligence | $4.69B in 2025 → $7.82B in 2030 (CAGR 10.78%). The SME segment grows fastest at 15.86% | Global demand planning solutions |
| Grand View Research | $11.71B in 2033 (CAGR 10.4%, 2025–2033) | Same |
| IDC Japan (March 2026, Japan's 2026 White Paper on Information and Communications) | ¥308.3B in 2025 → ¥2,385.1B in 2030 | Japan's AI platform market overall |

We found no market size for demand forecasting software in Japan alone. As a rough count of potential customers, Japan's 2024 Economic Census lists 964,106 wholesale and retail establishments and 371,131 accommodation and food service establishments (June 1, 2024, private establishments, all sizes).

The target is businesses with a few to a few dozen locations that have {{POS|A sales system at the register that records items, times and amounts for reporting}} or cart data but no dedicated forecaster.

### Competitors and deployments

| Company / service | What they do | What this research changes |
|---|---|---|
| Goals "HANZO Auto-Ordering" | For restaurant chains. Computes order quantities from weekday, weather, season, recipes, register and bookings. Raised ¥1B in {{debt financing|Raising money through loans or bonds instead of issuing shares}} in February 2026 | Context missing from bookings (roadwork, festivals, remodels) goes in as one sentence |
| SoftBank "Sakimiru" | Forecasts from weather and foot traffic. Pricing undisclosed | Covers context that weather and foot traffic miss |
| TRYETING "UMWELT" | No-code forecasting. Monthly S/M/L plans | Adjust with text instead of settings |
| Prediko (Shopify) | For e-commerce. $49 to $3,999 a month tied to annual {{GMV|Gross merchandise value: the total value of goods sold through the service}} | Sales and media placements go in as text |
| Nixtla TimeGPT | Developer API. Raised $16M in February 2026 | YomiMemo is a finished product for the shop floor, with free weights |
| Salesforce MoiraiAgent | Supports natural-language context. Public code is research-only | Chronos-3 allows commercial use |

Amazon Forecast stopped accepting new customers on July 29, 2024. Within our research we found no Japanese product for small businesses that advertises text-based adjustment.

The {{weights|The set of numbers inside an AI model that training decided}} are open to everyone, so existing players can add the same feature. Differentiation has to come from note templates, the number of integrations, and the input habit.

## Business model: per-store monthly SaaS focused on one industry

The models to learn from are Prediko (monthly pricing tied to annual GMV), Goals HANZO (per-store, with onboarding support), and Nixtla (open model plus API). YomiMemo centers on the Prediko style and adds an API later. As {{SaaS|Software used over the internet for a monthly fee instead of bought outright}}, it charges per store (per shop for e-commerce).

| Plan (tentative price) | For | Includes |
|---|---|---|
| Lite, about $49/month | 1 store, up to 50 items | Morning forecast, note adjustment, weekly total |
| Standard (TBD) | 2–10 stores | Store comparison, shared templates, POS integration |
| API (TBD) | POS vendors and contract developers | {{White-label|Providing a product you built under another company's brand}} text-steered forecasting |

$49 simply borrows Prediko's lowest price (for merchants under $100K annual GMV, not per store).

The main variable cost is the translator. Assuming one forecast means one item for one day, 50 items daily with the translator called every time is about 1,500 forecasts a month, or about $40.5 a month at the publisher's $27 per 1,000. Calling it only on days with a note (say 8 days a month) gives 400 forecasts, about $10.8. The publisher does not define how one forecast is counted, so both numbers rest on assumptions.

Launch starts narrow: restaurants with a few locations, a free diagnosis using partner shops' CSV files, and a measurement of how much Japanese notes help. If it works, ship the MVP and move from free trials to paid plans.

## Product: inside YomiMemo

From here on, this is our proposal based on the facts in the analysis memo, not a verified fact.

### Users and scenes

The target user is the manager of a two-location set-meal restaurant. They have a POS, and decide prep and ordering by gut feeling.

| Time | What the manager does | What happens in YomiMemo |
|---|---|---|
| 23:00 the day before | Writes one line on their phone ("roadwork at the station from tomorrow, 2 weeks") | The note is saved |
| 2:00 a.m. | Nothing | A nightly batch imports sales history and re-forecasts with the note |
| 8:30 a.m. | Checks the forecast board | Shows tomorrow's lunch guests and prep amounts, and what the note changed |
| 9:00 a.m. | Decides the week's order | Shows this week's total from the aggregation layer as an order guide |

For e-commerce, writing "featured on Instagram next week" changes the order guide for each {{SKU|The smallest unit for tracking stock. Different colors or sizes are separate SKUs}}.

### Main features

| Feature | What it does | Technology |
|---|---|---|
| History import | Collects daily per-item history from POS CSV or Shopify | Shopify API, pandas |
| Notes and templates | Pick from "roadwork", "festival", "remodel", "group booking" and add a date and a few words | Industry templates |
| Personal-name warning | Warns before saving if a word looks like a person's name | Rule-based input check |
| Re-forecast with notes | Shows the forecast with the note next to the one without | Translator LLM, Qwen3-Embedding-0.6B, Chronos-3 |
| Weekly order guide | Outputs the next 7 days' total and the peak in the period | Chronos-3 aggregation layer |
| Review | Shows the gap between forecast and actuals | Comparison with actuals |

![On the phone forecast board, the note "roadwork at the station from tomorrow" changes lunch prep amounts](fig:screen)

### System architecture

![How the manager's phone connects to the web app, nightly batch, Bedrock, Chronos-3 and data storage](fig:architecture)

- The client is a phone or PC browser. A nightly batch runs Chronos-3 Small on CPU in the company's own AWS account.
- Only the translator (Amazon Bedrock) is called externally, and only the note text is sent. History and forecasts stay in the company's database.

### Delivery

1. A web app for managers. It starts with uploading POS CSV files once a week.
2. A Shopify app, moving from a free trial to paid plans.
3. An {{API|A defined entry point that lets software exchange data}} for POS vendors, offered white-label.

### MVP and build order

The {{MVP|The first product with only the minimum features needed to test whether customers value it}} takes about 3 to 6 months with two engineers and one person who knows the shop floor (our estimate).

| Period | What to build | What to leave out |
|---|---|---|
| Months 0–2 | A way to compare error with and without notes using CSV from 3–5 partner shops | Screens, billing |
| Months 3–4 | CSV import, notes and templates, forecast board, weekly total | POS API integration, multiple stores |
| Months 5–6 | Review, name input restrictions, billing | API |
| Month 7 on | Shopify app, POS integrations, multiple stores, API | |

The first customers come from the free-diagnosis partner shops. If the effect doesn't show, you can stop before building any screens.

## Validation: a conditional go

| Item | Verdict | Reason |
|---|---|---|
| Strength of the customer problem | ○ | ¥1B-scale funding is flowing into auto-ordering for restaurants |
| Market size and growth | ○ | Demand planning grows about 10% a year; SMEs grow fastest (15.86%) |
| Competition and differentiation | △ | No equivalent SME product in Japan, but open weights make it easy to catch up |
| Technical maturity ({{TRL|Technology readiness level: a 1–9 scale of how close a technology is to real use; 6 means demonstrated in a near-real environment}} about 6) | △ | Figures are self-reported only. Effect in Japanese unknown. {{Fine-tuning|Further training a published model on your own data to fit your use}} not offered |
| Capital and time needed | ○ | MVP likely in a few months with a small team using OSS and customer data (estimate) |
| Regulation and legal (personal data) | △ | Notes may include names. Calling Bedrock requires explaining outsourcing and cross-border transfer |
| IP and licensing | △ | Weights are {{Apache 2.0|An open source license that allows commercial use, modification and redistribution}}, but the README badge says MIT. Training data and patents unchecked |
| Sales channels | △ | App marketplaces are available now. Japanese POS vendors need one-by-one deals |
| Profitability (price and retention) | △ | Low price from $49/month; depends on churn |
| Main risks and responses | △ | Incumbents copying it, not working in Japanese, translator cost and AWS dependence |

There is no ×, but there are seven △, so the go is conditional. The heaviest condition is **checking with real sales data whether Japanese notes actually reduce error**. No source reports accuracy in Japanese.

- For translator cost and AWS dependence, call it only on days with a note, and later build your own translator with a smaller or third-party LLM. Accuracy and cost for a self-built translator are not public.
- For personal data, ship the pre-save warning from day one.

## Summary

- It suits a team of two or three who know restaurants or retail and have a few partner shops.
- Before building anything, measure with partner shops' POS data and Japanese notes how much the off days improve.
- Build the MVP in 3 to 6 months for the industry where it works; if it doesn't, decide between a self-built translator and stopping.

## References

- [Amazon Science: Chronos-3](https://www.amazon.science/blog/introducing-chronos-3-steering-forecasts-with-natural-language)
- [Hugging Face: chronos-3](https://huggingface.co/amazon/chronos-3)
- [chronos-forecasting README](https://raw.githubusercontent.com/amazon-science/chronos-forecasting/main/README.md)
- [Let's Data Science](https://letsdatascience.com/blog/amazon-chronos-3-plain-english-forecasts-run-through-bedrock)
- [MarkTechPost](https://www.marktechpost.com/2026/12/05/amazon-chronos-3-time-series-foundation-model/)
- [Mordor Intelligence](https://www.mordorintelligence.com/industry-reports/demand-planning-solutions-market)
- [Grand View Research](https://www.grandviewresearch.com/press-release/global-demand-planning-solutions-market)
- [White Paper on Information and Communications 2026 (Japanese)](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/text/nd219100.txt)
- [2024 Economic Census (Japanese)](https://www.stat.go.jp/data/e-census/2024/pdf/kekka_k.pdf)
- [BRIDGE: Goals](https://thebridge.jp/2026/02/goals-raises-1-billion-yen-in-debt-financing-for-hanzo-expansion)
- [Sakimiru (Japanese)](https://www.softbank.jp/biz/services/analytics/sakimiru/)
- [BOXIL: UMWELT (Japanese)](https://boxil.jp/mag/a12367/)
- [Prediko pricing](https://www.prediko.io/pricing)
- [Shopify: Prediko](https://apps.shopify.com/prediko?locale=en)
- [Pulse 2.0: Nixtla](https://pulse2.com/nixtla-16-million-raised-for-time-series-intelligence-platform)
- [Nixtla: TimeGPT plans](https://www.nixtla.io/docs/introduction/timegpt_subscription_plans.md)
- [Google Research: TimesFM-3](https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/)
- [Salesforce: MoiraiAgent](https://www.salesforce.com/blog/moiraiagent/)
- [AWS: moving off Amazon Forecast](https://aws.amazon.com/blogs/machine-learning/transition-your-amazon-forecast-usage-to-amazon-sagemaker-canvas)
