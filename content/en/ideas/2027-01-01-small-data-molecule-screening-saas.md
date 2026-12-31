---
type: idea
product: Sukunayomi
title: "Sukunayomi: a CheMeleon molecular property prediction business"
keyword: CheMeleon molecular property prediction
slug: small-data-molecule-screening-saas
date: 2027-01-01
scale: small
level: Intermediate
description: CheMeleon, from MIT and BASF researchers, beat existing methods on scarce molecular data. A service design that sells the free model, operated, to R&D teams.
tags: [CheMeleon, materials informatics, drug discovery, machine learning, chemistry]
org: MIT (William H. Green lab) and BASF
stack: [CheMeleon pretrained weights, Chemprop, RDKit, mordredcommunity, scikit-learn, "one GPU (L4/A10 class)"]
sources:
  - https://news.mit.edu/2026/how-to-predict-molecule-behavior-with-scant-data-1106
  - https://arxiv.org/abs/2506.15792
  - https://pubs.acs.org/jcisd8/article/66/17/10692/5250516/Deep-Learning-Foundation-Models-for-Low-Data
  - https://github.com/JacksonBurns/chemeleon
  - https://raw.githubusercontent.com/JacksonBurns/chemeleon/main/LICENSE
  - https://raw.githubusercontent.com/chemprop/chemprop/main/LICENSE.txt
  - https://raw.githubusercontent.com/JacksonBurns/mordred-community/main/LICENSE
  - https://www.yano.co.jp/press-release/show/press_id/4179
  - https://www.prnewswire.co.uk/news-releases/material-informatics-market-worth-410-4-million-in-2030---exclusive-report-by-marketsandmarkets-302389751.html
  - https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf
  - https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121130.html
  - https://thebridge.jp/2023/05/mi-6-series-a-round-funding
  - https://monoist.itmedia.co.jp/mn/articles/2107/07/news047.html
  - https://www.schrodinger.com/platform/products/livedesign-ml/
  - https://www.env.go.jp/chemi/info/shinki/manual.pdf
analysis: runs/2027-01-01/ideas/analysis/chemeleon-low-data-molecular-property.md
source_sha: 8319072845be
---

> **Key points**
> - Researchers from MIT's William H. Green lab and BASF released CheMeleon, a pretrained model that predicts molecular properties even when experimental data is scarce (JCIM, September 14, 2026; MIT News, November 6, 2026).
> - The idea: sell validation on their own data and a prediction tool to drug discovery startups and agrochemical and chemical R&D teams in Japan that have only a few hundred measurements, as a {{PoC|a small trial to check whether something works before adopting it in full}} followed by a monthly fee.
> - On the paper's benchmarks, CheMeleon had a 75% win rate against 68% for the standard {{Random Forest|a classical machine learning method that has many decision trees predict separately and takes the majority vote or average as the answer}}, and it won 29 of 30 activity prediction tasks. The model and its weights are free under the MIT License.

## Research: using formulas designed by chemists as the "teacher"

Researchers who make new drugs or materials spend days to weeks to synthesize one molecule and measure its properties. The measured data they accumulate is only a few dozen to about a thousand points. They want to use {{machine learning|a way of computing that learns patterns from data and gives answers about things not yet seen}} to predict ahead, but {{deep learning|a way of learning with neural networks of many stacked layers; the more data there is, the better it tends to perform}} was known to lose to simple, long-established methods when the training data falls below a thousand points.

Researchers from the William H. Green lab in MIT's Department of Chemical Engineering and from BASF published a paper on this weakness, "Deep learning foundation models for low-data regimes from classical molecular descriptors". It appeared in the peer-reviewed Journal of Chemical Information and Modeling dated September 14, 2026, and MIT News covered it on November 6. The model is named CheMeleon.

The trick is in how it is {{pretrained|preparation in which a model learns the basics from a large amount of data before learning the real task}}. Usually experimental values or quantum chemistry results serve as the examples, but both contain scatter or bias. Instead, the team used "numbers that come out the same no matter who computes them", defined by chemists over many years: {{descriptors|indicators that turn a molecule's shape, weight, polarity and so on into numbers; the formulas are fixed, so they can be reproduced}}. For 1 million molecules picked at random from PubChem, they computed 1,613 descriptors with software called Mordred, and had a {{graph neural network|a machine learning model that treats a molecule as a diagram of atoms as points and bonds as lines, and reads those connections}} practice predicting them.

The model has about 10 million {{parameters|numbers inside a model that are adjusted by training; more of them raise expressive power but also the amount of data needed for training}}, on the small side compared with today's large models.

### Why this can be a business

What the research showed is not "accuracy is high across the board" but **high accuracy at the stage where there are only a few dozen to a thousand measurements**. That is what can be sold.

Many existing molecular design packages assume large companies with tens of thousands of data points in house. A lab whose data is a CSV of a few hundred rows could not take part. CheMeleon gives that segment a reason to use deep learning. A model to follow is [YomiMemo: a Chronos-3 demand forecast that a manager's note can adjust](/ideas/chronos-3-demand-forecast-saas), which brought a time series forecasting model into retail ordering. It has the same shape: the model itself is public, and the value lies in deciding whose work it is plugged into, and where.

## How it works: from a drawing of a molecule to a number

![Flow in which a molecular structure written in SMILES passes through a network pretrained on descriptors, is fine-tuned on customer data, and becomes a predicted value with uncertainty](fig:how-it-works)

From the entrance onward:

1. The input is {{SMILES|a notation that writes a molecule's structure as a single line of text; for example, water is O and ethanol is CCO}}, a string that describes the molecular structure, in the very form researchers write in their experiment records.
2. It is turned back into connections of atoms and bonds and passed through a {{D-MPNN|a network in which atoms send information to each other through bonds and build up the features of the whole molecule}}. Each atom exchanges with its neighbors repeatedly, giving a set of a few hundred numbers for one molecule.
3. The initial values of this D-MPNN are the CheMeleon weights. Practicing on the descriptors of 1 million molecules has given it "an eye for molecules".
4. New layers are attached after it, and the whole is {{fine-tuned|having a pretrained model learn a little from your own data to adapt it to the prediction you want}} on the customer's measurements (for example, 100 solubility values).
5. The output is a predicted value. This is outside the research, but in practice you add uncertainty and a judgment of the {{applicability domain|the range of molecules, neither too similar to nor too far from the training data, for which a prediction can be trusted}} yourself.

It is like having a new hire solve 1 million chemistry textbook exercises and then showing them 100 entries from your company's lab notebook. What the textbook teaches is only how to read the shape of a molecule, not any particular drug effect. That is why fine-tuning is needed.

### What's new

![The difference between conventional pretraining on noisy experimental values or biased quantum calculations and CheMeleon's use of descriptors fixed by calculation](fig:before-after)

The thing to watch is the gap with Chemprop, the same network trained from random values. The win rate rose from 32% to 75%, so in this control it can be read that whether pretraining was done made the difference. This comparison alone does not determine which kind of pretraining is good.

| Point of comparison | Compared with | CheMeleon |
|---|---|---|
| Example data | Experimental values contain scatter, quantum calculations contain bias | 1,613 descriptors with fixed formulas |
| Win rate on 28 Polaris / TDC tasks | Chemprop (random initial values) 32%, MoLFormer 39%, MolCLR 14% | 75% (21 wins). Second-place minimol has 71% (20 wins) |
| Comparison with a classical method | Deep learning loses to Random Forest at 68% (19 wins) | Beats Random Forest |
| 30 MoleculeACE tasks (activity prediction) | Random Forest 50%, minimol 40% | 97% (29 wins). 30/30 on only the molecules where activity drops sharply |

The conditions also matter. No model had its hyperparameters tuned, and the win rates are values over five different random seeds, counting results that a statistical test cannot distinguish as wins too. The gap with second place is 21 wins to 20, and the paper itself writes that it is "slightly ahead".

The evaluation used items leaning toward drug discovery, such as solubility, {{ADMET|a group of properties describing how a drug is absorbed, distributed, metabolized and excreted in the body, and whether it is toxic}} and biological activity. It does not include viscosity or heat resistance, which people want to know for materials and cosmetics. All material uses are treated as unverified in this article too.

### Tech stack

| Layer | What to use |
|---|---|
| Model | CheMeleon pretrained weights (fetched automatically by Chemprop 2.2.0 and later, MIT License) |
| Comparison model | scikit-learn's Random Forest (Morgan count fingerprints plus RDKit descriptors) |
| Libraries | Chemprop (PyTorch / Lightning), RDKit, mordredcommunity (BSD-3) |
| Data | The customer's CSV of measurements (SMILES and measured values); PubChem, ChEMBL and ToxCast for advance validation |
| Compute | Fine-tuning takes tens of minutes to a few hours on one GPU (L4 / A10 class). Inference also runs on a CPU |
| Parts to add yourself | Uncertainty estimation, applicability domain judgment, a template for {{cross-validation|a way of measuring real predictive ability by repeatedly splitting the data at hand into parts for training and for checking answers}} |

## Market: AI for materials development is growing, but figures of very different sizes sit side by side

The market figures cover different scopes depending on the research firm. What to look at is not the size of the amounts but what is being counted.

| Source | Figures | Scope counted |
|---|---|---|
| Yano Research Institute (October 28, 2026) | 7.2 trillion yen worldwide and 600 billion yen in Japan in 2030 | Investment in AI used for materials development, including autonomous labs and in-house R&D investment |
| MarketsandMarkets (March 3, 2025) | $170.4 million in 2025 to $410.4 million in 2030 (19.2% a year) | Sales of software and services for {{materials informatics|the field that uses data analysis and machine learning to develop materials and molecules}} |
| Statistics Bureau of Japan (2026 survey) | R&D spending in fiscal 2025 of 1,768.3 billion yen in pharmaceuticals and 1,076.7 billion yen in chemicals | Corporate R&D spending by industry within Japan |

The top two differ by three to four orders of magnitude, so both serve only as a rough upper bound. The target is R&D departments that handle small molecules whose structure can be drawn as one, have a few dozen to a thousand measurements, and have no dedicated data analyst. Development where formulation or process conditions are the main factor falls outside, and departments with tens of thousands of data points are well served by their own Random Forest. No sourced estimate of the number of such companies or the amount was found, so none is given.

According to the 2026 White Paper on Information and Communications from Japan's Ministry of Internal Affairs and Communications, 86.4% of Japanese companies use generative AI in their work, but the most common use, about 70%, is help with meeting minutes and email writing. The slow adoption in research and development can be read as room for a hands-on support service. Still, "lagging behind" is not the same as "will buy".

### Competitors and implementations

| Company or service | What it does | What differs when this research is used |
|---|---|---|
| MI-6 "miHub" | A SaaS for planning experiments on formulations and process conditions. Raised 650 million yen in a Series A in May 2023, about 1.4 billion yen in total. Used by more than 100 chemical and materials companies | Its main field is searching combinations of ingredients. Predicting properties from molecular structure is a different entry point: a neighbor, not a substitute |
| Matlantis (PFN and ENEOS) | A SaaS for using atomic-level simulation from a browser. Pricing is quoted individually and not public | Targets properties that physics calculations can produce. CheMeleon is given a small number of measurements, so it can handle activity and toxicity, which are hard to obtain by calculation |
| Schrödinger LiveDesign ML | An integrated platform for drug discovery. Works with a central data warehouse to predict hundreds of properties. Pricing not public | Assumes an in-house data infrastructure is in place, which is heavy for a stage of a few hundred CSV rows |
| Chemprop / CheMeleon itself | Open source under the MIT License. Chemprop 2.2.0 and later fetch the weights automatically | Both a competitor and the raw material. It is free, so the place to put a price is not the model but the operation around it |

A search as of January 1, 2027 found no commercial service that puts CheMeleon up front. On the other hand, according to MIT News, 9 of the top 20 entries in an OpenADMET prediction contest used CheMeleon, and Professor Green says that one pharmaceutical company told its whole staff to "start with CheMeleon when modeling properties". It is known to work in practice, yet no business has packaged it as a product.

## Business model: charging for what surrounds a free model

There are two real examples to draw on. MI-6 has published its pattern of adding hands-on support by staff with data science backgrounds to a no-code monthly SaaS and gathering prospects with weekly webinars. Matlantis does not publish prices and lowers the barrier to entry with individual quotes and a trial period.

The payers are heads of research labs and development departments. What they buy is "an answer on whether it really works on our own data" and "a state that keeps running even if the person in charge quits", not the model itself.

| Stage | Contents | How to price it |
|---|---|---|
| Paid PoC | Retrospective validation on customer data, comparison with Random Forest | Several million yen per company (a provisional price; no source for market rates) |
| Monthly prediction tool | Upload a CSV to get predicted values, uncertainty and warnings for out-of-domain molecules | A monthly fee by number of researchers (provisional) |
| Monthly operation support | Retraining as data grows, accuracy monitoring, reports for in-house explanation | An addition to the monthly fee (provisional) |

The costs are cloud fees and labor. The model is free and fine-tuning takes tens of minutes to a few hours on one GPU, so compute costs are small and labor makes up most of the cost in the launch period. The more the validation pattern becomes a template, the higher the margin.

The order is to do a few PoCs and settle the validation procedure, turn it into a product and move to a monthly fee, and add operation support last. Selling the monthly tool alone makes pricing hard, because the same thing is available for free.

## Product: what Sukunayomi consists of

From here on is a design by the author based on the facts in the research memo. It is not an existing product.

### Users and scenes

The assumed user is a researcher in charge of synthesis at a drug discovery startup of about 40 people. They synthesize three to five compounds a week and send activity measurements out to a contract lab. Their Excel file holds the structures and measured values of 170 compounds.

| Time | What the researcher does | What happens in Sukunayomi |
|---|---|---|
| Monday 9:30 | Adds the 12 measurements that arrived last week to Excel and drags the file onto the screen | Retrains on 170 plus 12 and shows the cross-validation scores next to Random Forest |
| Monday 10:00 | Pastes in 48 candidate molecules for synthesis | Attaches predicted values and uncertainty, and warns about 9 molecules outside the applicability domain |
| Monday 14:00 | Shows the top 8 molecules in a meeting and decides on 4 to synthesize | Lists the grounds for the judgment (similar known molecules) |

Prediction does not replace judgment. The role goes only as far as providing material to narrow down which molecules to synthesize next.

### Main features

| Feature | What it does | Technology used |
|---|---|---|
| CSV import | Choosing the SMILES and measurement columns makes them training data. Errors in structures are pointed out at import | Structure checking with RDKit |
| Fine-tuning on your own data | Fine-tunes CheMeleon on the few dozen to a thousand points at hand | Chemprop, CheMeleon weights, one GPU |
| Side-by-side comparison | Also trains a Random Forest on the same split and uses whichever scores better | scikit-learn, cross-validation |
| Prediction and uncertainty | Adds how far each predicted value can be trusted | Ensembles, quantile regression |
| Applicability domain warning | Marks molecules far from the training data so they are not taken at face value | Judgment by distance between feature vectors |
| Suggestions for what to measure next | Ranks molecules likely to add more information at the top and outputs them as meeting material | Sorting based on uncertainty |

![Screen listing predicted values and uncertainty for candidate molecules, out-of-domain warnings, and a score comparison with Random Forest](fig:screen)

### System architecture

![Connections from the researcher's browser to the training and inference server, the model store and the version distributed to the customer's VPC](fig:architecture)

There are two key points. Molecular structures are trade secrets, so the same functions are packaged into containers, providing a route to run them inside the customer's company or in the customer's cloud. The other is to bring the pretrained weights in house and pin them. A design that fetches them from outside every time stops working at customers that do not allow external communication.

### Delivery form

There are three: a web app on a shared cloud (Tokyo region), a container version installed in the customer's environment, and an API called from an {{ELN|electronic lab notebook, software that replaces paper lab notebooks and manages experiment records in a database}} or a compound registration system. The container version is prepared to pass review by the intellectual property and IT departments.

### Applications and adoption

| Application | Basis and status |
|---|---|
| Screening agrochemical candidates | The paper's MoleculeACE predicts biological activity against targets, so the task has the same shape. However, the data comes from drug discovery |
| Pre-filtering for toxicity screening | On 20 difficult items of the US EPA's ToxCast, suitability for estimation from similar substances was checked (treated as reference; the figures are not given in the body of the paper) |
| Properties of materials and cosmetic ingredients | Unverified. The paper's evaluation does not include viscosity or heat resistance. Confirm with a paid PoC before expanding |

There are three ways to adopt it: add a prediction column to an ELN or compound management system, build it into an existing materials informatics SaaS as a model for low-data cases, or have a contract analysis company attach predicted values to its reports. Because it is under the MIT License, building it in needs no license negotiation (apart from checking the license of the weights).

To try it yourself, install Chemprop 2.2.0 or later and run training, and the CheMeleon weights are fetched automatically. The entry point is the [chemeleon repository on GitHub](https://github.com/JacksonBurns/chemeleon), and the Polaris benchmarks used in the paper can be reused as an evaluation pattern.

Alongside the trend of building huge models from huge data, this is a different path: a small model, taught by knowledge that people have accumulated, wins on small data. The idea of building an in-house model from a small number of correct answers is also covered in [Minarai: build an in-house reasoning model from answers alone](/ideas/commitment-tuning-small-reasoning-model).

### MVP and development order

This is a process that assumes starting with a small team.

| Category | Contents |
|---|---|
| Included | CSV import, fine-tuning, side-by-side comparison with Random Forest, predicted values and uncertainty, applicability domain warnings, CSV export of results |
| Not included | ELN integration, API, suggestions for what to measure next, container version, simultaneous training on multiple properties |

The author estimates that one person who understands chemistry and one or two engineers can get a first version running in three to four months. There is no source for the effort; it is worked back from the research memo's judgment that the model and libraries are free and fine-tuning runs on one GPU.

The first customers would be sought in drug discovery and agrochemical R&D departments that handle small-molecule activity and ADMET, the same area as the paper's evaluation. Company booths at academic conferences, referrals from contract synthesis and analysis companies, and MI-6-style webinars are candidates, none of them tested by us. The channels would not be narrowed until three companies have taken a PoC; after that, expand to the container version, API integration and validation on materials.

## Validation: no outright failures, but two conditions apply

| Item | Rating | Reason |
|---|---|---|
| Strength of customer problem | △ | There are adoption cases at major pharmaceutical companies, but no source shows that the targeted small and mid-sized R&D departments in Japan have the same pain |
| Market size and growth | ○ | Materials informatics: $170.4 million in 2025 to $410.4 million in 2030 (19.2% a year, MarketsandMarkets) |
| Competition and differentiation | △ | MI-6, Matlantis and Schrödinger are neighbors. There is an opening, on condition that the value is put on the operation side |
| Technology maturity | ○ | Published in a peer-reviewed journal, validated on 58 benchmarks, integrated into Chemprop, used in practice by pharmaceutical companies |
| Required funds and time | ○ | Free model, one-GPU scale. A few people and millions to tens of millions of yen can reach a PoC |
| Regulation and legal | △ | Notification of a new chemical substance under Japan's Chemical Substances Control Law requires test results, which predicted values cannot replace. Confidentiality of customers' structural information is a precondition |
| IP and licensing | △ | Chemprop and chemeleon are under the MIT License and mordredcommunity under BSD-3. However, the license statement for the weights on Zenodo could not be retrieved and is unconfirmed |
| Sales channels | △ | Starts with no existing route to R&D departments. MI-6's pattern can be imitated but has not been tested by us |
| Profitability | △ | The model is free, so the tool alone is hard to price. Competitors also keep prices private, so market rates cannot be checked |

There are four risks and countermeasures. Customers being able to run the free Chemprop themselves is avoided by selling validation design, the applicability domain and in-house explanation together. Being unverified for materials and cosmetics is handled by limiting early customers to activity and ADMET work. The small gap with second-place minimol is absorbed by an operation that always runs multiple models side by side. The unconfirmed license of the weights is checked against the actual files before commercial use, and if necessary the pretraining is redone from PubChem.

## Summary

- The first thing to check is the license statement of the pretrained weights on Zenodo. Whether commercial use is allowed is decided here.
- Next, build the validation procedure on public data and get it to a reproducible state, including the comparison with Random Forest.
- The customer candidates are drug discovery and agrochemical R&D departments with a few dozen to a thousand measurements and no dedicated data analyst. Start with a paid PoC and move the patterns that worked to a monthly fee.
- Properties of materials and cosmetics are not in the paper's evaluation. A step to confirm them with your own data is needed before selling.

## References

- [MIT News (2026-11-06)](https://news.mit.edu/2026/how-to-predict-molecule-behavior-with-scant-data-1106)
- [CheMeleon paper (arXiv)](https://arxiv.org/abs/2506.15792)
- [The same paper (JCIM, 2026-09-14)](https://pubs.acs.org/jcisd8/article/66/17/10692/5250516/Deep-Learning-Foundation-Models-for-Low-Data)
- [CheMeleon repository (GitHub)](https://github.com/JacksonBurns/chemeleon)
- [CheMeleon LICENSE (MIT)](https://raw.githubusercontent.com/JacksonBurns/chemeleon/main/LICENSE)
- [Chemprop LICENSE (MIT)](https://raw.githubusercontent.com/chemprop/chemprop/main/LICENSE.txt)
- [mordredcommunity LICENSE (BSD-3)](https://raw.githubusercontent.com/JacksonBurns/mordred-community/main/LICENSE)
- [Survey of the market for AI in materials development, Yano Research Institute (Japanese)](https://www.yano.co.jp/press-release/show/press_id/4179)
- [Material Informatics Market (MarketsandMarkets)](https://www.prnewswire.co.uk/news-releases/material-informatics-market-worth-410-4-million-in-2030---exclusive-report-by-marketsandmarkets-302389751.html)
- [Survey of Research and Development 2026, Statistics Bureau of Japan (Japanese)](https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf)
- [2026 White Paper on Information and Communications, Ministry of Internal Affairs and Communications (Japanese)](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd121130.html)
- [MI-6 Series A funding, THE BRIDGE (Japanese)](https://thebridge.jp/2023/05/mi-6-series-a-round-funding)
- [Launch of Matlantis, MONOist (Japanese)](https://monoist.itmedia.co.jp/mn/articles/2107/07/news047.html)
- [LiveDesign ML (Schrödinger)](https://www.schrodinger.com/platform/products/livedesign-ml/)
- [New chemical substance notification manual, Ministry of the Environment (Japanese)](https://www.env.go.jp/chemi/info/shinki/manual.pdf)
