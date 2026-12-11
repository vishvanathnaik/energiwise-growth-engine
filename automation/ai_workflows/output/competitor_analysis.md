# Competitor analysis

Source: `automation/ai_workflows/examples/competitor_observations_EXAMPLE.csv` · scale 1–5 (higher = stronger) · missing observations shown as – and never imputed.

| Company | Pricing disclosed on site | Short lead form | Verifiable reviews | Content cadence | Mobile page speed | Local landing pages | Paid social activity |
|---|---:|---:|---:|---:|---:|---:|---:|
| Competitor A (EXAMPLE) | 2.0 | 4.0 | 4.4 | 4.0 | 2.4 | 5.0 | 5.0 |
| Competitor B (EXAMPLE) | 1.0 | 1.5 | 3.5 | 2.0 | 3.1 | 2.0 | 2.3 |
| Competitor C (EXAMPLE) | 3.0 | 2.8 | 2.9 | 3.0 | 3.5 | 1.3 | 1.0 |
| EnergiWise (own site) | 5.0 | 2.2 | 1.0 | 3.5 | – | 2.0 | 1.0 |

## Leaders per dimension (competitors only)

- **Pricing disclosed on site:** Competitor C (EXAMPLE) (3.0)
- **Short lead form:** Competitor A (EXAMPLE) (4.0)
- **Verifiable reviews:** Competitor A (EXAMPLE) (4.4)
- **Content cadence:** Competitor A (EXAMPLE) (4.0)
- **Mobile page speed:** Competitor C (EXAMPLE) (3.5)
- **Local landing pages:** Competitor A (EXAMPLE) (5.0)
- **Paid social activity:** Competitor A (EXAMPLE) (5.0)

## White space (no competitor scores above 3.0)

- Pricing disclosed on site

## Not scored (fewer than 4 observations)

- Competitor D (EXAMPLE)

## Scoring rules

- Price transparency = recorded 1–5 rating · Low friction = 5 − 0.25×(fields−4) − 0.5×(steps−1)
- Proof = 1 + log10(review count) × rating ÷ 4 (no reviews = 1) · Content = 1 + posts per month ÷ 2
- Speed = PageSpeed mobile ÷ 20 · Local = 1 + local pages ÷ 3 · Paid social = 1 + active Meta ads ÷ 6 (all clamped to 1–5)
- A high *low-friction* score is not automatically good: shorter forms can lower lead quality (see experiments EXP-05).
