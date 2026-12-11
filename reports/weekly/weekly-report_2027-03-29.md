# Weekly performance report — week of 2027-03-29 (to 2027-04-04)

> **Data label: SYNTHETIC.** These numbers are simulated for a portfolio project; they are not real campaign results.

## Headline

- Spend €4,481 · leads 94 · qualified 53 · consultations booked 31 · contracts 5
- Paid media: CPL €72 · cost per qualified lead €121 · cost per consultation €195 (paid spend ÷ paid-channel outcomes)
- Contracts this week: 5 — weekly contract counts are too small to judge channel efficiency; use the quarterly CAC view.

## By channel

| Channel | Spend | Leads | WoW | Qualified | Consults | CPL | Cost/qual. lead | Session→lead |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| direct | €0 | 3 | -50% | 1 | 0 | n/a | n/a | 1.09% |
| email | €0 | 4 | -33% | 2 | 1 | n/a | n/a | 1.96% |
| organic_search | €0 | 20 | +18% | 8 | 7 | n/a | n/a | 1.90% |
| paid_search | €2,774 | 42 | +20% | 28 | 17 | €66 | €99 | 4.89% |
| paid_social | €1,707 | 20 | +67% | 9 | 6 | €85 | €190 | 1.29% |
| referral | €0 | 5 | +67% | 5 | 0 | n/a | n/a | 6.25% |
| ALL | €4,481 | 94 | +19% | 53 | 31 | n/a | n/a | 2.33% |

Unpaid channels and the ALL row show CPL as n/a: unpaid costs (content, tooling) are not in this daily feed, and dividing paid spend by all leads would mix incompatible numerator and denominator. Blended CAC incl. non-media cost: `analytics/sql/05_blended_kpis.sql`.

## Anomalies (> ±25% vs trailing 4-week average, base ≥ 10)

- **organic_search** leads: 20 vs 4-week avg 16 (+27%)

## Budget pacing vs plan (paid media)

| Channel | Plan (pro rata) | Actual | Deviation |
|---|---:|---:|---:|
| paid_search | €2,769 | €2,774 | +0% |
| paid_social | €1,731 | €1,707 | -1% |

## Data quality checks

- No issues found

## Method

Ratios are computed from summed numerators and denominators for the week (never averages of daily ratios).
Anomaly flags are prompts for investigation, not conclusions; weekly volumes are small and noisy.
