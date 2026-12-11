# 5-minute interview talk track

Use with `interview-deck.html` (or `interview-deck.pdf` / `slides/slide-1..7.png`). Timings are targets; total ≈ 5:00.
EnergiWise GmbH is **fictional** and all performance data is **synthetic** — say so in the first 20 seconds.

| Slide | Time | Cumulative |
|---|---|---|
| 1 Title | 0:20 | 0:20 |
| 2 Problem | 0:45 | 1:05 |
| 3 Strategy | 0:45 | 1:50 |
| 4 Execution | 0:50 | 2:40 |
| 5 Measurement | 0:50 | 3:30 |
| 6 Rigour | 0:50 | 4:20 |
| 7 Next | 0:40 | 5:00 |

---

**Slide 1 — Title (0:20)**
"This is a portfolio project: a growth marketing engine for a fictional German home-solar and battery installer, EnergiWise. The company is invented and all performance numbers are synthetic — what's real is the system: a working website, CRM logic, analytics, experiments and a financial model, all runnable from one repository."

**Slide 2 — Problem (0:45)**
"German home solar got harder to sell. Sales slowed in 2025, the feed-in tariff for new systems is 7.7 cents while households pay about 37 cents for grid power. So a kilowatt-hour you use yourself is worth about five times one you export. The product is no longer 'sell power to the grid', it's 'use your own power'.
In my worked example — Berlin, 4,500 kWh a year — PV alone saves about €1,140 a year, PV plus battery about €1,480. And I show openly that the battery increment on its own pays back in 13.5 years. Being honest about that is the strategy: trust is the bottleneck."

**Slide 3 — Strategy (0:45)**
"Research covered 35 cited sources and competitor positioning. Large players compete on financing and scale; nobody owns radical transparency on economics. So the positioning is: numbers you can check. Three personas — family planner, independence-seeker, battery-retrofit owner. Psychology is used ethically: ranges instead of 'up to' claims, no fake urgency, proof that can be verified. The €30k monthly budget split is an assumption, gated by a 90-day roadmap with weekly checkpoints."

**Slide 4 — Execution (0:50)**
"This is the architecture, and the legend matters. Solid boxes are implemented and tested: a Next.js site with 24 pages, a savings calculator, a three-step lead form with consent-gated tracking, a local CRM with transparent lead scoring and nurture journeys, SQL analytics, experiment statistics and the financial model. Dashed boxes are simulated — synthetic data, an email outbox instead of sending. Dotted boxes are proposed: Google Ads, Meta, GA4, HubSpot — the import files and configs are ready, but nothing is connected and no money was spent."

**Slide 5 — Measurement (0:50)**
"The financial model has sixteen documented assumptions and three scenarios. The tornado shows what moves twelve-month contribution most — and it's close rate, then gross margin, then lead-to-consultation. Cost per lead is only fourth. So the lever is sales, not ad spend. To hit a €1,600 CAC target you need a close rate of at least 21 %. The conservative case loses money at every budget level, which means: validate before you scale, and only add budget while marginal CAC stays below gross profit per contract divided by 1.5."

**Slide 6 — Rigour (0:50)**
"The part I'm proudest of is that the evidence changed the plan. The model showed a one-month sales lag, so only about 29 of the 60 planned Q1 contracts could close inside Q1 — I restated the goal. The power analysis showed that at this traffic only 20–25 % effects are detectable in five weeks — so only bold tests, pooled traffic. A simulation showed daily peeking inflates false positives to 28 % — so fixed horizons. And I caught a funnel query mixing denominators and replaced it with reconciled checks. Quality: 45 unit tests, 29 end-to-end checks, zero accessibility violations, reproducible data."

**Slide 7 — Next (0:40)**
"With real data I would first validate close rate and margin with sales, launch Search in two regions with Meta for retargeting and a hold-out test, connect CRM and offline conversions before scaling budget, and run the weekly report with marginal-CAC budget rules.
Why me: chemical engineering taught me mass balances, sensitivity analysis and unit discipline. A funnel is a mass balance; a budget decision is a sensitivity question. I want to apply that to marketing in the energy transition. Thank you."

---

## If they cut you to 2 minutes
Slide 2 (problem, 30 s) → slide 4 (what's real vs simulated, 30 s) → slide 5 (close rate is the lever, 30 s) → slide 6 (evidence changed the plan, 30 s).

## Words to avoid
"Generated X leads", "improved conversion by Y %", "managed €30k budget" — none of that happened. Say "modelled", "simulated", "designed", "built and tested".
