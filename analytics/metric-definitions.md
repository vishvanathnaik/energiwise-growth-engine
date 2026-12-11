# Metric Definitions & Formula Rules

> Applies to all SQL (`analytics/sql`), the dashboard and the financial model. Results in this project are computed on **SYNTHETIC** data.

## 1. Rules for valid ratios
1. **Numerator and denominator must come from the same population and the same scope.** Example: CTR uses *paid* clicks ÷ *paid* impressions — never all sessions ÷ paid impressions.
2. **Paid-media metrics (CTR, CPC, CPM, CPL, ROAS) are undefined for channels without spend or impressions** (organic, email, referral, direct). They are shown as `n/a`, not 0 — a zero CPL would wrongly suggest "free leads" while ignoring content and tooling costs.
3. **Ratios are computed from sums, not averaged**: CPL = Σspend ÷ Σleads, never mean(daily CPL).
4. **Division by zero → NULL** (`NULLIF(x, 0)` in SQL, `div()` in the dashboard).
5. **Funnel steps form a strict chain** (each step ⊆ previous step). Lead qualification is *not* a chain step because consultations can also come from non-qualified leads; it is reported as a side metric.
6. **Cohort attribution**: contracts and revenue belong to the *lead date* (cohort view). This differs from a finance view by signing date.
7. **Blended CAC** is only shown for the unfiltered view because non-media costs (content, tooling, referral rewards) are not allocated to regions/channels.

## 2. Definitions

| Metric | Formula | Inputs exist for | Note |
|---|---|---|---|
| CTR | clicks ÷ impressions | Paid search, paid social | |
| CPC | spend ÷ clicks | Paid | |
| CPM | spend ÷ impressions × 1,000 | Paid | |
| Session→lead CVR | leads ÷ sessions | All channels | |
| CPL | spend ÷ leads | Paid | |
| Cost per qualified lead | spend ÷ leads with score ≥ 60 | Paid | Score rules: `automation/config/scoring_rules.json` |
| Cost per consultation (CPQC) | spend ÷ consultations booked | Paid | **Primary optimisation metric** |
| Media CAC (channel) | channel spend ÷ channel contracts | Paid | Excludes non-media costs |
| Media CAC (paid, dashboard tile) | Σ paid spend ÷ contracts from paid channels | Paid | |
| Media CAC (SQL blended KPI) | Σ media spend ÷ **all** contracts | All | Credits organic/referral contracts to the budget → lower |
| Blended CAC | (media + non-media marketing cost) ÷ all contracts | All | Company-level KPI; target €1,600 (A-02) |
| ROAS (revenue) | cohort contract revenue ÷ spend | Paid | High in solar because order values are large; use with margin |
| Gross-margin ROAS | revenue × gross margin ÷ spend | Paid | Used in financial model (margin assumption A-12) |
| Lead→consultation | consultations booked ÷ leads | All | |
| Show rate | consultations held ÷ booked | All | |
| Close rate | contracts ÷ consultations held | All | |

## 3. Synthetic Q1 readout (simulated — not real results)
| KPI | Simulated value | Plan target | Reading |
|---|---|---|---|
| Blended CAC | €1,999 | ≤ €1,600 | ▲ above target — diagnose close rate |
| Close rate (held → contract) | 14.6 % | 25 % (plan A-08) | Main gap; sales-side issue in the simulation |
| Paid search CPL | €75 | ≤ €90 | ✓ |
| Paid social CPL | €84 | ≤ €70 | ▲ |
| Consultations | 313 | 240 | ✓ above plan |
| Lead score: A vs C lead→contract | 8.0 % vs 0.6 % | A ≥ 2× C | ✓ score separates outcomes |

**Interpretation (of the simulation):** top-of-funnel is on plan; the gap to target CAC is created after the consultation. In a real business the next step would be a sales-process review (offer turnaround time, financing friction, objection handling), not more ad budget. Because these numbers come from a generator whose parameters we chose, they demonstrate the *analysis method*, not a finding about the market.
