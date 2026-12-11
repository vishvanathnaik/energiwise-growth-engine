# Integrated Acquisition Strategy

> All budgets, rates and targets are **planning assumptions [ASSUMPTION]** for a fictional company. No campaign has run and no money has been spent. Assumption IDs (A-xx) are shared with `/financial-model/assumptions.csv`.

## 1. Objective & North-Star
- **Business objective:** Qualified consultation bookings that convert to installations.
- **North-Star metric:** *Qualified consultations booked per week* (lead score ≥ 60 and booked slot).
- **Quarter-1 goal (A-01):** 240 qualified consultations, 60 signed contracts, blended CAC ≤ €1,600 (A-02).
  - *Update after financial modelling (`financial-model/README.md`):* with a ~1-month lead→contract lag, only ~29 contracts can be signed **inside** Q1 in the base case; Q1 leads yield ~46 eventually. Restated goal: **240 consultations held in Q1; ≥ 45 contracts from Q1 leads, measured end of Q2**. The €1,600 CAC target requires a close rate ≥ ~21 %.

## 2. Funnel architecture

| Stage | Definition | Primary channels | KPI |
|---|---|---|---|
| TOFU — Awareness | Reach homeowners in 4 regions | Meta, Instagram, LinkedIn organic, YouTube | Reach, CPM, CTR, video ThruPlay |
| MOFU — Education | Engage with economics content | SEO articles, calculator, email nurture | Engaged sessions, `calculator_complete`, scroll depth |
| BOFU — Conversion | Capture & book | Google Search, retargeting, landing pages | CVR, CPL, `book_consultation` |
| Post-sale | Advocacy | Referral programme, review requests | Referral rate, NPS |

## 3. Channel plan

| Channel | Objective | Audience | Funnel | Monthly budget (A-03) | Share | Key KPI & target [ASSUMPTION] |
|---|---|---|---|---|---|---|
| **Google Search** | Capture active demand | High-intent searchers in 4 regions | BOFU | €12,000 | 40 % | CPL ≤ €90, lead→consult ≥ 30 % |
| **Meta (FB/IG)** | Create demand, retarget | Homeowners 35–65, interest + lookalike (when data exists) | TOFU/MOFU | €7,500 | 25 % | CPM ≤ €12, CPL ≤ €70 (lower quality expected) |
| **SEO & content** | Compounding organic demand | Researchers (Katrin, Sabine) | MOFU | €3,600 (writer/freelance) | 12 % | 20 ranking pages top-20 by month 6 |
| **YouTube / LinkedIn** | Credibility, Thomas persona | Tech-oriented homeowners | TOFU | €1,500 | 5 % | View rate, engaged visits |
| **Email / CRM** | Nurture to booking | Leads, calculator users | MOFU/BOFU | €900 (tooling) | 3 % | Nurture → booking ≥ 8 % |
| **Referral** | Peer effects [S26] | Customers & their neighbours | BOFU | €2,400 (rewards, both sides) | 8 % | ≥ 10 % of contracts from referral by month 6 |
| **Testing reserve** | A/B tests, new formats | — | — | €2,100 | 7 % | Learning velocity |
| **Total** | | | | **€30,000/month** | 100 % | |

### Channel principles
- **Search first** because demand exists and intent is high; Meta second for demand creation where search volume is thin.
- **SEO is the long-term moat**: transparent-economics content is defensible and compounding.
- **Retrofit (Sabine)** runs as its own campaign line — lower ticket, faster cycle, different keywords.
- **Geo-discipline:** Berlin = outer districts only; Brandenburg = Berlin belt postcodes; Munich = city + Landkreis; Hamburg = outer districts + Pinneberg/Stormarn/Harburg belts.

## 4. Budget re-allocation rules (weekly)
1. Any campaign with CPL > 1.5× target for 2 consecutive weeks *and* ≥ 30 clicks/ad group → cut budget 30 %.
2. Re-allocate to the campaign with the lowest **cost per qualified consultation** (not CPL) — optimise for the downstream metric.
3. Do not judge Meta on last-click alone; use the GA4 data-driven model + CRM source field, and a geo hold-out test in month 3.

## 5. KPI tree
```
Contracts = Sessions × Lead CVR × Lead→Consult × Consult show × Close rate
CAC       = Total acquisition spend ÷ Contracts
CPQC      = Spend ÷ Qualified consultations
```
Full formula definitions: `/analytics/metric-definitions.md`.
