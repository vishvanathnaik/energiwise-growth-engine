# Sample experiment analysis — SYNTHETIC

> All results below come from **simulated** data. We chose the true effects ourselves (stated per test), so the
> outputs only demonstrate that the analysis pipeline and decision rules work. They are **not** evidence of any real uplift.

## 1. Baselines from the synthetic Q1 dataset

- Sessions/day: 473 · lead-form starts/day: 26.9 · calculator starts/day: 103.6
- Form-start rate (starts ÷ sessions): 5.70% · form completion (leads ÷ starts): 40.2%
- Calculator completion: 60.5% · lead → consultation booked: 31.7%
- Form start among calculator completers: **20% — ASSUMPTION** (the synthetic data does not link these steps per user)

## 2. Power plan (α = 0.05 two-sided, power 80 %, 50/50 split, whole weeks, min. 14 days)

Traffic share per page group is an ASSUMPTION (the synthetic data has no page-level split): entry pages 60 %, service pages 40 %, /preise 15 %.

| Test | Unit | Baseline | MDE (rel.) | n per arm | Days | ≤ 8 weeks? |
|---|---|---:|---:|---:|---:|:---:|
| EXP-01 Hero headline (pooled entry pages) | home + segment-LP sessions (~283.8/day) | 5.70% | 15% | 12,362 | 91 | ✗ |
| EXP-01 Hero headline (pooled entry pages) | home + segment-LP sessions (~283.8/day) | 5.70% | 25% | 4,643 | 35 | ✓ |
| EXP-02 Savings messaging (two-sided) | calculator completers (~62.7/day) | 20.00% | 15% | 2,943 | 98 | ✗ |
| EXP-02 Savings messaging (two-sided) | calculator completers (~62.7/day) | 20.00% | 25% | 1,094 | 35 | ✓ |
| EXP-03 Verifiable proof block | service-page sessions (~189.2/day) | 5.70% | 15% | 12,362 | 133 | ✗ |
| EXP-03 Verifiable proof block | service-page sessions (~189.2/day) | 5.70% | 25% | 4,643 | 56 | ✓ |
| EXP-04 CTA language | all sessions (~472.9/day) | 5.70% | 10% | 27,210 | 119 | ✗ |
| EXP-04 CTA language | all sessions (~472.9/day) | 5.70% | 20% | 7,104 | 35 | ✓ |
| EXP-05 Form length 3 vs 2 steps | form starters (~26.9/day) | 40.23% | 15% | 1,057 | 84 | ✗ |
| EXP-05 Form length 3 vs 2 steps | form starters (~26.9/day) | 40.23% | 25% | 384 | 35 | ✓ |
| EXP-06 Product presentation /preise | pricing sessions (~70.9/day) | 5.70% | 20% | 7,104 | 203 | ✗ |
| EXP-06 Product presentation /preise | pricing sessions (~70.9/day) | 5.70% | 30% | 3,291 | 98 | ✗ |

**Reading:** at the Q1 traffic level, only large effects are detectable in a reasonable time. Small copy tweaks
(≈ 5–10 % relative) would need many months. Consequences for the roadmap: test bold alternatives, prefer metrics high in the
funnel or with high baselines (form completion), pool paid + organic traffic, and do not run overlapping tests on the same page.

## 3. EXP-05 form length (simulated true effect: completion ×1.20; booked/starter 13 % → 12 %)

### SYNTHETIC_EXP-05_form_length

| Arm | Visitors | Conversions | Rate | 95 % CI (Wilson) |
|---|---:|---:|---:|---|
| control_3_steps | 760 | 296 | 38.95% | 35.54% – 42.46% |
| variant_2_steps | 760 | 369 | 48.55% | 45.02% – 52.10% |

- SRM check: χ² = 0.00, p = 1.0000 → OK
- Difference: +9.61 pp (relative +24.7%), 95 % CI +4.64 to +14.57 pp, p = 0.0002
- Bayesian supplement: P(variant > control) = >99.9%
- Guardrail `booked`: control 13.95% vs variant 10.66%; lower bound -6.06 pp vs margin -2.79 pp → **not shown non-inferior ✗**
- **Decision (pre-registered rule): DO NOT SHIP - guardrail not shown non-inferior**

Interpretation: Primary metric: completion +25% relative, CI +4.6 to +14.6 pp — significant. Guardrail: bookings per form starter 13.9% → 10.7%. The simulated *true* drop was only 1 pp; with ~760 starters per arm the non-inferiority bound cannot rule out a larger loss, so the rule blocks shipping. This is the scenario the guardrail exists for: a shorter form can win on completions while sending sales leads that book less. Next step would be a longer run or a variant that moves the removed questions into the booking confirmation, not a launch.

## 4. EXP-04 CTA language (simulated true effect: ×1.05, i.e. small)

### SYNTHETIC_EXP-04_cta_language

| Arm | Visitors | Conversions | Rate | 95 % CI (Wilson) |
|---|---:|---:|---:|---|
| control_beratung_buchen | 10,500 | 638 | 6.08% | 5.64% – 6.55% |
| variant_persoenliche_rechnung | 10,500 | 606 | 5.77% | 5.34% – 6.23% |

- SRM check: χ² = 0.00, p = 1.0000 → OK
- Difference: -0.30 pp (relative -5.0%), 95 % CI -0.94 to +0.33 pp, p = 0.3496
- Bayesian supplement: P(variant > control) = 17.5%
- **Decision (pre-registered rule): INCONCLUSIVE - keep control (or simpler option); effect smaller than detectable**

Interpretation: a 5 % relative effect is below the detectable size for this sample, so the expected outcome is
*inconclusive*. That is the correct answer, not a failure — the rule says keep control.

## 5. SRM example (planned 50/50, observed 53/47)

### SYNTHETIC_SRM_example_broken_split

| Arm | Visitors | Conversions | Rate | 95 % CI (Wilson) |
|---|---:|---:|---:|---|
| control | 11,200 | 676 | 6.04% | 5.61% – 6.49% |
| variant | 9,850 | 556 | 5.64% | 5.21% – 6.12% |

- SRM check: χ² = 86.58, p = 0.0000 → **MISMATCH**
- Difference: -0.39 pp (relative -6.5%), 95 % CI -1.03 to +0.24 pp, p = 0.2278
- Bayesian supplement: P(variant > control) = 11.4%
- **Decision (pre-registered rule): INVALID - sample ratio mismatch; fix assignment/tracking before reading results**

A sample-ratio mismatch usually means broken assignment, bots, or a tracking tag firing in one arm only. Results are not read.

## 6. Why we do not peek (A/A simulation, no true difference)

- 2,000 simulated A/A tests, 28 days × 200 visitors/arm/day, 5 % baseline
- False-positive rate with one look at the planned end: **4.7%** (≈ the 5 % we accept)
- False-positive rate if we stop at the first daily p < 0.05: **27.7%**

Hence: fixed horizon set in advance, or a sequential method (e.g. alpha spending / always-valid p-values) if early stopping is needed.

## 7. Statistical limitations

- Low volume: high-ticket B2C (≈ 11 leads/day in the synthetic data) cannot support many concurrent tests; prioritise.
- The business outcome (signed contract) happens weeks later and is rarer still; primary metrics are proxies (form start/completion). Guardrails on lead quality and booking rate guard against optimising for low-quality leads.
- Multiple metrics/variants inflate false positives — one primary metric per test, pre-registered.
- Novelty effects and seasonality (spring demand peak for solar) — run whole weeks and avoid comparing across seasons.
- Users switch devices; cookie-based assignment under-counts returning visitors. Consent refusals remove a share of users from measurement — compare consent rates between arms as an extra SRM-style check.
- Bayesian P(variant > control) is shown for readability but is not the decision rule; it is not a probability that the uplift is large.
