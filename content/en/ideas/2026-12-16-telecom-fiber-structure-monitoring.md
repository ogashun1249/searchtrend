---
type: idea
product: HashiMiru
title: "HashiMiru: bridge monitoring over existing telecom fiber"
keyword: fiber optic sensing bridge monitoring business
slug: telecom-fiber-structure-monitoring
date: 2026-12-16
scale: large
level: Intermediate
description: Stanford tracked six bridges using existing telecom fiber. HashiMiru is a sensor-free bridge monitoring service for cities, conditional on carrier cooperation.
tags: [fiber optic sensing, DAS, bridge inspection, infrastructure, smart city]
org: Stanford University
stack: [DAS interrogators (Sintela / Silixa / NEC), carrier dark fiber, operational modal analysis, time-series DB, GIS and bridge register integration]
sources:
  - https://news.stanford.edu/stories/2026/12/structures-as-sensors-health
  - https://www.nature.com/articles/s41467-026-76935-0
  - https://sustainabilityforum.stanford.edu/ideas-hall-project/telecomdas-scalable-vibration-sensing-with-existing-telecommunication-fiber-optic-cables/
  - https://arxiv.org/abs/2409.05820v5
  - https://www.grandviewresearch.com/industry-analysis/structural-health-monitoring-shm-market
  - https://www.marketsandmarkets.com/PressReleases/structural-health-monitoring.asp
  - https://www.grandviewresearch.com/press-release/global-distributed-acoustic-sensing-market
  - https://www.marketsandmarkets.com/PressReleases/distributed-acoustic-sensing.asp
  - https://www.mlit.go.jp/road/sisaku/yobohozen/pdf/r07/r07_08maint.pdf
  - https://www.nec.com/en/global/solutions/ofs/
  - https://news.livedoor.com/article/detail/27283311/
  - https://www.prosus.com/news-insights/2024/fibersense-raises-us-dollar-14m-round-led-by-prosus-ventures
  - https://www.newswire.ca/news-releases/prisma-photonics-raises-30m-to-scale-ai-driven-fiber-sensing-platform-for-power-grid-and-security-infrastructure-856773375.html
analysis: runs/2026-12-16/ideas/analysis/stanford-telecom-fiber-structures-as-sensors.md
source_sha: a47106a520ad
---

> **Key points**
> - On December 7, 2026, Stanford Report covered work by Professor Hae Young Noh's team that tracked the vibration of six bridges using existing telecom fiber.
> - The idea is HashiMiru, an annual service sold with a telecom carrier that lets municipal road managers watch every bridge along a telecom cable without installing sensors.
> - Japanese government statistics show that 51% of the 51,046 bridges needing early or urgent action have not been started. The idea is conditional on cooperation from the carrier that owns the fiber.

## Research: turning telecom cables into bridge sensors

Stanford Report (December 7, 2026) introduced "structures as sensors" from Professor Hae Young Noh's team. The idea is to read health, traffic, crowds and infrastructure condition from the vibration of buildings, roads, bridges and telecom {{optical fiber|Hair-thin strands of glass that carry data as light. A telecom cable holds many of them}}.

At its core is a 2026 Nature Communications paper (DOI 10.1038/s41467-026-76935-0). Using existing telecom cables and no new sensors, the team tracked how six bridges in San Jose and South Korea respond to daily traffic. The Stanford Sustainability Forum summary says it "accurately estimates millimeter-level displacement and structural parameters", but gives no accuracy figures. We could not obtain the full paper.

At city scale, the team observed three BTS concerts (over 50,000 people) with a device more than 2.4 km away, and ran a one-month study with the San Jose transportation department, Sintela and Silixa during the World Cup. Earlier work (Nature Communications 2025) used 50 km of existing fiber as a {{seismic array|A network of many seismometers that locates sources from how shaking travels}}.

### Why this can become a business

Continuous bridge monitoring used to mean installing sensors on each bridge, so cost grew with the number of bridges. With this research, one device can watch many bridges along a fiber at once. Stanford Report describes it as "tens of thousands of virtual sensors across a city from one device". For understaffed Japanese municipalities, it could fill the gaps between the five-year mandatory inspections.

## How it works: bridge motion from flickers in reflected light

![An interrogator on the telecom fiber reads changes in reflected light, which signal processing and structural analysis turn into displacement and vibration modes per bridge](fig:how-it-works)

The technology is {{DAS|Distributed acoustic sensing: using a whole optical fiber as a line of vibration sensors}}. Here is the data flow, step by step.

1. In the carrier's central office, an {{interrogator|A measuring device that sends light into a fiber and reads the reflections that come back}} is connected to an unused strand ({{dark fiber|Installed fiber strands not used for communication}}) or a spare wavelength.
2. When a car crosses a bridge, the bridge shakes and the fiber in the cable attached to it undergoes {{strain|A tiny stretch or squeeze of a material under force}}.
3. Strain changes the reflected light. The interrogator records where along the fiber the change happened and how strong it was, at many points.
4. Space-time filters remove noise and correct for offsets caused by the fiber not being firmly attached to the bridge (imperfect coupling).
5. From the bridge sections of the signal, {{operational modal analysis|A method that estimates the frequencies and shapes a structure likes to vibrate at, using only everyday shaking such as traffic}} identifies {{vibration modes|The characteristic patterns and frequencies at which a structure vibrates}} and estimates displacement.
6. Machine learning detects early signs of anomalies, and the same data yields traffic and crowd classification.

The biggest challenge is noise from imperfect coupling. The summary calls the method "highly robust" but gives no numbers.

Vibration data is huge, so the design thins it at the {{edge|Computers placed near where data is produced, processing it on the spot}} in the central office and sends it to a cloud {{time-series DB|A database built to store large volumes of timestamped measurements and query them by period}}.

### What's new

![Conventional monitoring with sensors on every bridge vs one existing telecom fiber watching several bridges](fig:before-after)

| Point | Before (dedicated sensors) | This research (existing fiber) |
|---|---|---|
| Sensors | {{Accelerometers|Sensors that measure how strongly and in which direction something shakes}} and more on each bridge | No new sensors |
| Coverage of one device | Only the equipped bridge | 50 km of existing fiber in earlier work. The publisher speaks of "tens of thousands of virtual sensors" |
| Real-world proof | Widely sold as products | Six bridges (US and Korea). Millimeter-level displacement and structural parameters (figures unconfirmed) |
| Weak points | Cost grows with the number of bridges | Bridges without a cable nearby can't be seen. Coupling noise |

### Tech stack

| Layer | What to use |
|---|---|
| Measurement | DAS interrogators (equipment from Sintela, Silixa, NEC and others) |
| Fiber | Carrier dark fiber or spare wavelengths |
| Signal processing | Space-time filters, denoising, coupling correction |
| Structural analysis | Operational modal analysis, displacement estimation |
| Machine learning | Anomaly detection, traffic and crowd classification |
| Data platform | Edge downsampling, cloud time-series DB |
| Integrations | {{GIS|A system that manages and analyzes location-based data layered on maps}}, the {{bridge register|Records for each bridge: location, type, year built, inspection results}} |
| Ground truth | Past inspection records, accelerometer readings |

## Market: SHM is worth billions, but our slice has no number

Estimates for {{structural health monitoring|Continuously measuring vibration and strain of structures with sensors to catch damage early; SHM for short}} (SHM), which measures the condition of bridges and other structures continuously, vary widely by research firm.

| Study | Figures | Scope |
|---|---|---|
| Grand View Research | $4.4B in 2025 → $17.8B in 2033 (19.4% a year, 2026–33). Bridges and dams were the largest use in 2025 | SHM overall (global) |
| MarketsandMarkets | $2.5B in 2024 → $4.1B in 2029 (10.4% a year). Civil infrastructure is the largest | SHM overall (global) |
| Grand View Research | $1.30B in 2030 (10.9% a year, 2024–30) | DAS overall (global, incl. oil and gas, power, security) |
| MarketsandMarkets | $462M in 2020 → $792M in 2025 (11.4% a year, published 2020) | DAS overall (global) |

The two SHM figures differ by about 1.8x, and both include aerospace and energy.

Demand in Japan can be read from the Ministry of Land, Infrastructure, Transport and Tourism's road maintenance annual report (FY2025).

- Japan has about 730,000 bridges, and local governments manage about 670,000 of them.
- 51,046 bridges were rated {{grade III or IV|Japan's road bridge inspection grades run from I to IV; III and IV need early or urgent action}} in inspections. Of those, 25,864 (51%) have not started remedial work.
- Bridges over 50 years old are expected to reach about 44% in 2026 and about 67% in 2036.

The target slice (the {{SAM|Serviceable available market: the part of the whole market your product can actually reach}}) is bridges owned by municipalities and others that have a telecom cable attached or buried nearby but no budget for dedicated sensors, plus city transportation departments. We found no count of such bridges, so we give no size figure.

### Competitors and deployments

| Company / service | What they do | What this research changes |
|---|---|---|
| NTT, NTT East/West, NEC | Fiber sensing over IOWN APN. Visualized traffic volume and speed in Osaka over five existing fiber routes totaling 37 km (Dec 2023 – Jan 2024) | Trials focused on traffic, with no bridge displacement. NTT owns the fiber |
| NEC Optical Fiber Sensing | Measures vibration and more over about 100 km of existing fiber at about 50 cm resolution. Tested on Verizon's commercial network in 2019 | No bridges on its product page. Has the equipment and analytics, so it could catch up |
| FiberSense (Australia) | Monitoring of existing fiber networks as a service. Raised $14M in 2024 | Closest business model. Separate by focusing on structural indicators |
| Prisma Photonics (Israel) | AI fiber sensing for power grids and security. Raised $30M in October 2025 | Different target markets |
| COWI, Sixense, Geokon and others | Hardware and services that put dedicated sensors on bridges | Many bridges along the fiber at once, with no installation work |

## Business model: an annual monitoring service with a carrier

There are three models to learn from.

| Model | Example | How HashiMiru uses it |
|---|---|---|
| Sensing as a service | FiberSense | Annual fee by route length and bridge count. We own the equipment and pay for fiber use |
| Carrier value-added service | NTT and NEC, NEC with Verizon | The carrier sells it; analytics are licensed or shared through {{revenue share|A contract that splits revenue with a partner at an agreed ratio}} |
| From short contracts to continuous monitoring | Stanford's World Cup study | Move from short event or disaster contracts to continuous monitoring |

The payers are municipal road departments, expressway companies and railways. There is no comparable price in our sources, so instead of a figure we set out how to price it.

- For road managers: a monthly fee per bridge plus an amount based on route length. Ask for quotes on accelerometers for each bridge and on periodic inspections, and price below them.
- For carriers: a revenue share, with the ratio depending on who owns the equipment in the central office.
- Short packages: quoted by section and number of days.

| Plan | For | Includes |
|---|---|---|
| Annual monitoring (price TBD) | Municipal road managers | Vibration trends per bridge, anomaly alerts, inspection priority list |
| Analytics license (rate TBD) | Carriers | Central-office equipment and analytics API bundled into the carrier's offering |
| Short package (price TBD) | Transportation and disaster departments | Traffic, crowd and roadbed risk before and after events or heavy rain |

Launch goes in this order.

1. Sign a contract with one carrier on fiber use and data handling.
2. Partner with a municipality or expressway company and compare results against conventional inspections on a few bridges.
3. Confirm whether it can serve as a support technology for mandatory inspections.
4. Expand to other municipalities as an annual service.

### Why it needs large investment, and side businesses you can join

It needs equipment, fiber-use contracts and several years of comparative trials. There is no source for the required amount, so even the order of magnitude is unknown. The analysis memo judged that a few people with tens of millions of yen could not show the value of watching many bridges at once.

The likely owners are carriers or the large inspection firms and civil engineering consultants that partner with them. Equipment would come from Sintela, Silixa or NEC, and the method would be used through joint research with Stanford. We could not confirm whether Stanford holds patents or licenses.

Small teams still have work around the edges.

- Data preparation that links bridge registers and inspection records to fiber locations
- Dashboards and GIS integrations for municipalities
- Collecting accelerometer ground truth and running comparisons under contract
- Maintenance of central-office equipment and edge computers

## Product: inside HashiMiru

From here on, this is our proposal based on the facts in the analysis memo, not a verified fact.

### Users and scenes

The target user is a city road maintenance engineer in charge of bridges. A small team covers many bridges and is busy planning inspections and ordering repairs.

| Time | What the engineer does | What happens in HashiMiru |
|---|---|---|
| Overnight | Nothing | The central office downsamples signals and computes vibration modes and displacement per bridge |
| 8:30 a.m. | Opens the dashboard on a PC | The map shows the area's bridges and flags those whose vibration changed since last month |
| Morning | Opens a flagged bridge | Shows the frequency trend, last inspection grade and year built side by side |
| Afternoon | Arranges an extra visual check | Exports the priority list as CSV |

HashiMiru does not issue inspection grades. It does not replace visual inspection; it gives material for deciding which bridge to visit next.

### Main features

| Feature | What it does | Technology |
|---|---|---|
| Bridge map | Shows bridges along the fiber, colored by whether they can be monitored | GIS, bridge register, fiber routes |
| Vibration trends | Monthly charts of mode frequency and displacement per bridge | Operational modal analysis, displacement estimation, time-series DB |
| Change alerts | Email and on-screen alerts when vibration leaves its past range | Machine learning anomaly detection |
| Inspection matching | Lines up past grades and repair history and outputs a priority list | Bridge register integration |
| Comparison report | Shows the gap between fiber estimates and accelerometers or inspections | Comparison with ground truth |

![On the PC dashboard, selecting a flagged bridge on the map shows its mode trend and last inspection grade](fig:screen)

### System architecture

![How the central-office interrogator and edge connect to cloud analytics, the time-series DB, municipal browsers and the bridge register](fig:architecture)

- Only features thinned at the central-office edge go to the cloud, and results are linked to the time-series DB and the bridge register.
- It never reads communications, but it can infer the movement of people and cars, so data handling must be agreed with the municipality.

### Delivery

1. A web dashboard for municipalities, moving from a trial agreement through tender to an annual contract.
2. Central-office equipment and an analytics API for carriers.
3. Short monitoring packages for large events and disasters.

### MVP and build order

| Scope | Contents |
|---|---|
| In | One device in a central office, vibration and displacement trends for a few bridges, a comparison report against accelerometers, a screen with only a map and charts |
| Out | Automatic anomaly alerts, traffic and crowd classification, multiple routes, carrier API |

The target is one route of one carrier and a few bridges of one municipality. There is no source for duration or headcount. Our rough guess: a team covering signal processing, structural engineering and software, about a year to install and prepare comparisons, then several years of comparison against conventional inspections. Only after the error is known to be acceptable do alerts and other routes follow.

## Validation: a strong problem with many conditions

| Item | Verdict | Reason |
|---|---|---|
| Strength of the customer problem | ○ | 51% of 51,046 bridges needing action have not started. Bridges over 50 years reach about 67% in 2036 (MLIT) |
| Market size and growth | △ | SHM is $2.5–4.4B growing 10–19% a year, with a wide spread. Size of our slice unknown |
| Competition and differentiation | △ | Bridge structural indicators are not in competitors' public materials. NTT and NEC are ahead and own the fiber |
| Technical maturity | △ | Six real bridges and city-scale trials. Roughly {{TRL|Technology readiness level: a 1–9 scale from research to practical use}} 5–6. Accuracy figures not confirmed in the paper |
| Capital and time needed | △ | Needs equipment, fiber use and years of comparison trials. No source for the amount |
| Regulation and legal | △ | Need to confirm it can support mandatory inspections. Needs data agreements and fiber-use contracts |
| IP and licensing | △ | Stanford patents and licenses unconfirmed. Core DAS technology belongs to equipment makers |
| Sales channels | △ | Municipalities require tenders and trials. A carrier partnership is effectively a prerequisite |
| Profitability | △ | An annual service promises recurring revenue, but price examples are not public |
| Main risks and responses | △ | In-house development by carriers, accuracy limits from coupling noise, position in the inspection system. Responses below |

There is no ×, but there are nine △. The analysis memo's verdict is a "conditional go" with three conditions.

1. A carrier cooperates, or the carrier itself runs the business.
2. Confirm accuracy figures and the terms for code and data in the full paper.
3. Confirm the relationship with mandatory inspections (whether it counts as an inspection support technology).

The biggest risk is that NTT, NEC and others who own the fiber and equipment add bridge analytics themselves. The response is a joint venture with a carrier and building up comparison data against conventional inspections first. The position in the inspection system can be tested by applying to MLIT's new-technology program.

Here are the points the analysis memo could not confirm: the 2026 paper's full text (accuracy, terms for code and data, conflicts of interest), Stanford's patents and licenses, treatment in Japan's inspection system, the number of bridges with a cable nearby, and competitor pricing. All of these need filling in before a business decision.

## Summary

- The likely owners are fiber-owning carriers, or inspection firms and civil engineering consultants that partner with them.
- The first step is to confirm accuracy and terms in the full paper, and ask Stanford about joint research or licensing.
- Then run a trial on one route and a few bridges, compare against accelerometers, and test its status as an inspection support technology through MLIT's program.
- A small team can enter through data work on registers and fiber routes, or through comparison contracts.

## References

- [Stanford Report (December 2026)](https://news.stanford.edu/stories/2026/12/structures-as-sensors-health)
- [Nature Communications paper (2026, tracking six bridges)](https://www.nature.com/articles/s41467-026-76935-0)
- [TelecomDAS (Stanford Sustainability Forum)](https://sustainabilityforum.stanford.edu/ideas-hall-project/telecomdas-scalable-vibration-sensing-with-existing-telecommunication-fiber-optic-cables/)
- [50 km of existing fiber in San Jose (arXiv)](https://arxiv.org/abs/2409.05820v5)
- [Structural Health Monitoring Market (Grand View Research)](https://www.grandviewresearch.com/industry-analysis/structural-health-monitoring-shm-market)
- [Structural Health Monitoring Market (MarketsandMarkets)](https://www.marketsandmarkets.com/PressReleases/structural-health-monitoring.asp)
- [Distributed Acoustic Sensing Market (Grand View Research)](https://www.grandviewresearch.com/press-release/global-distributed-acoustic-sensing-market)
- [Distributed Acoustic Sensing Market (MarketsandMarkets)](https://www.marketsandmarkets.com/PressReleases/distributed-acoustic-sensing.asp)
- [Road Maintenance Annual Report FY2025 (MLIT, Japanese)](https://www.mlit.go.jp/road/sisaku/yobohozen/pdf/r07/r07_08maint.pdf)
- [Optical Fiber Sensing (NEC)](https://www.nec.com/en/global/solutions/ofs/)
- [NTT and NEC IOWN APN fiber sensing trial (livedoor News, Japanese)](https://news.livedoor.com/article/detail/27283311/)
- [FiberSense raises US$14m round led by Prosus Ventures (Prosus)](https://www.prosus.com/news-insights/2024/fibersense-raises-us-dollar-14m-round-led-by-prosus-ventures)
- [Prisma Photonics Raises $30M (Newswire)](https://www.newswire.ca/news-releases/prisma-photonics-raises-30m-to-scale-ai-driven-fiber-sensing-platform-for-power-grid-and-security-infrastructure-856773375.html)
