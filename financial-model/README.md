# Financial model — acquisition economics (12 months, 3 scenarios)

> **Every input is an ASSUMPTION for a fictional company.** The model shows how marketing spend turns into contracts and
> gross profit, and which assumptions matter most. It is not a forecast and not a company P&L (no overhead, tax, financing,
> warranty provisions or working capital).

## Run

```bash
python3 financial-model/financial_model.py               # scenarios, sensitivity, budget levels, Excel, tornado.html
python3 financial-model/savings_model.py                 # household savings example (twin of website/src/lib/savings.ts)
python3 -m unittest discover -s financial-model/tests -v # 6 tests: TS↔Python parity, Excel↔Python parity, invariants
node scripts/render_html_png.cjs financial-model/output/tornado.html financial-model/output/tornado.png 1010 light 1
```

## Files

| File | Content |
|---|---|
| `assumptions.csv` | Register: ID, value per scenario, rationale/source, **how to validate** |
| `EnergiWise_financial_model.xlsx` | Live formulas. Pick scenario in `Model!C2`; edit yellow cells on `Assumptions`. Recalculated in LibreOffice by the test suite and checked against Python for all 3 scenarios |
| `output/scenario_monthly.csv`, `scenario_summary.csv` | Month-by-month and totals |
| `output/sensitivity_tornado.csv`, `tornado.png` | One-at-a-time sensitivity on cohort contribution |
| `output/cac_grid_close_x_cpl.csv` | Two-way grid: close rate × CPL → cohort CAC |
| `output/budget_levels.csv` | €20k–50k/month with rising CPL (elasticity A-16) and **marginal** CAC |
| `output/break_even.csv` | Break-even close rates |
| `savings_model.py` | Customer-side savings maths used on the website |

## Model logic (per month t)

```
paid leads      = budget × paid share ÷ CPL × demand index(t)
non-paid leads  = min(ceiling, start × (1+growth)^(t−1)) × demand index(t)
held            = leads × booked rate × show rate
signed(t)       = held(t − sales lag) × close rate          net = signed × (1 − cancellations)
installs(t)     = min(capacity, backlog + net(t − install lag))   revenue recognised = installs × AOV
gross profit    = revenue × gross margin                    contribution = gross profit − total marketing spend
cohort CAC      = spend ÷ contracts that this year's leads eventually produce
calendar CAC    = spend ÷ contracts signed inside the calendar year
```

Why two CAC definitions: in a launch year, December's leads sign in January, so calendar CAC overstates cost. Cohort CAC
is the decision metric; calendar CAC shows the cash-timing reality. Mixing them is the "incompatible denominator" trap
described in `analytics/metric-definitions.md`.

## Results (12 months, €30k/month)

| Metric | Conservative | Base | Optimistic |
|---|---:|---:|---:|
| Leads | 3,114 | 4,272 | 5,428 |
| Consultations held | 623 | 1,126 | 1,710 |
| Net contracts signed in year | 66 | 195 | 377 |
| **Cohort CAC** | **€4,587** | **€1,701** | **€877** |
| Calendar CAC | €5,445 | €1,848 | €955 |
| Gross profit per contract | €3,410 | €4,698 | €6,080 |
| GP per contract ÷ cohort CAC | 0.7 | 2.8 | 6.9 |
| Cohort contribution after marketing | **−€92k** | €634k | €2.13m |
| Revenue recognised in year | €0.72m | €2.74m | €5.01m |
| Month cumulative contribution turns positive | never (−€201k at Dec) | month 6 | month 4 |

**Sensitivity (tornado):** close rate (A-08) dominates — €336k to €883k contribution between its conservative and optimistic
values — followed by gross margin (A-12), lead→consultation (A-07) and CPL (A-05). Lags and capacity change *timing*, not
cohort economics.

**Break-even (base funnel):** close rate ≥ **21.3 %** is needed to meet the €1,600 CAC target; ≥ **7.2 %** to cover marketing
from gross profit. The synthetic Q1 data showed 14.6 % — between the two (simulated, not a finding).

## What the model says about the plan

1. **The Q1 goal needs restating.** "240 qualified consultations and 60 contracts in Q1" (A-01): the base case reaches
   ~245 consultations held in Q1, but only ~29 contracts are signed *inside* Q1 because of the lead → contract lag; Q1 leads
   eventually produce ~46 contracts. Recommended goal: *240 consultations held in Q1; ≥ 45 contracts from Q1 leads, measured
   at the end of Q2*. (Flagged in `strategy/acquisition-strategy.md`.)
2. **The CAC target (€1,600) is only met if the close rate is ≥ ~21 %.** That makes sales-process quality — offer speed,
   clarity, financing — a marketing KPI. Validate it before scaling spend.
3. **The conservative case loses money at every budget level** (−€15k at €20k/month, −€262k at €50k/month): if early data
   looks like this, cutting spend and fixing conversion beats buying more leads.

## Budget allocation recommendations

| Situation (after 6–8 weeks of real data) | Recommendation |
|---|---|
| Close rate unvalidated (< 50 held consultations) | Hold total at **€25–30k/month**; keep the 7 % testing reserve; no scaling |
| Base-like economics (close ≈ 20 %, CPL ≈ €85) | Stay at **€30k**. Moving to €35k adds ~17 contracts/year at a **marginal** CAC of ~€3,600 — still below GP per contract (€4,698) but far above the €1,600 target; scale only if the board accepts a marginal GP:CAC near 1.3 |
| Optimistic-like (close ≥ 25 %, CPL ≤ €70) | Step up in €5k increments while **marginal CAC < GP per contract ÷ 1.5** (≈ €4,000 at optimistic margin); marginal CAC stays ~€1,600–1,800 up to €50k, so marketing economics justify scaling — but installation capacity (30/month) is **already binding at €30k** (≈ 39-install backlog by December): add crews before adding spend |
| Conservative-like | Cut to €20k, move budget from Meta prospecting to Search + retargeting, and fix the sales funnel before re-scaling |

Channel mix (from synthetic Q1, simulated): Search media CAC €1,724 vs Meta €1,951 — shift budget toward Search only
up to where its marginal CPL rises (impression-share limits), and keep Meta at least at retargeting level until a geo
hold-out test (roadmap week 12) measures its incremental effect; last-click attribution under-credits Meta.

Rule for every decision: compare **marginal** CAC (Δspend ÷ Δcontracts from a budget step test), not the average.

## What must be validated first (in order of impact)

1. **Close rate (A-08)** — first 100 held consultations; biggest swing in the model.
2. **Gross margin (A-12)** — real COGS per job (hardware quotes, installation hours, scaffolding, grid registration). No public source was found; current values are placeholders.
3. **Lead → consultation (A-07)** and **CPL (A-05)** — first 6–8 weeks of live campaigns with ≥ 100 leads.
4. **AOV and segment mix (A-10)** — signed contracts by segment; retrofit is cheaper and faster, independence larger.
5. **CPL elasticity (A-16)** — ±20 % budget step tests per campaign; drives every scaling decision.
6. **Cancellations (A-13), lags (A-11, A-15), capacity (A-14)** — operations data; affects cash timing more than unit economics.

## Limitations

Deterministic point estimates (no probability distribution); one-at-a-time sensitivity ignores correlated drivers
(e.g. cheaper leads often close worse); constant budget per month; demand index is an assumption; no customer lifetime value
(referrals, EMS subscriptions, battery retrofits for existing PV customers) — a conservative omission.
