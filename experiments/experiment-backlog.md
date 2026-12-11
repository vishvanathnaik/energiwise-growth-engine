# Experiment backlog — 6 pre-registered A/B tests

> **Status: PLANNED, none run.** Baselines and durations come from the SYNTHETIC Q1 dataset
> (`experiments/output/power-plan.csv`). Re-run `python3 experiments/run_sample_analysis.py` with real GA4 numbers before starting any test.
> Sample analyses on simulated data: `experiments/output/sample-analysis.md`.

## Shared rules (apply to every test)

| Rule | Setting |
|---|---|
| Design | Two arms, 50/50, randomised per browser (first-party cookie `ew_exp`), assignment logged as GA4 event `experiment_exposure` (`experiment_id`, `variant`) |
| Analysis | Fixed horizon, whole weeks, min. 14 days; two-sided two-proportion z-test, α = 0.05, power 80 %; 95 % CI of the absolute difference |
| Validity | SRM check (χ², p < 0.001 = invalid); consent-rate comparison between arms; bot filter; no changes to the page mid-test |
| Guardrails | One-sided non-inferiority, margin 10 % relative unless stated; a failed guardrail blocks shipping even if the primary metric wins |
| Decision | **Ship** if p < 0.05, CI entirely > 0 and guardrails pass. **Keep control** if inconclusive (no "directional wins"). **Stop early** only for a broken experience (errors, SRM) — never for a good-looking result |
| Ethics | Both arms must pass the claim rules in `strategy/brand-guidelines.md` and the dark-pattern list in `strategy/consumer-psychology.md`; no fake scarcity, no fabricated proof, no pre-ticked consent in any arm |
| Concurrency | Max. one test per page element; tests on different elements use independent randomisation and are checked for interaction at readout |

## Prioritisation and schedule

Ranking uses expected learning value × feasibility at current traffic (from the power plan), not a guessed uplift.

| Rank | Test | Feasible at Q1 traffic? (MDE 25 %) | Slot |
|---|---|---|---|
| 1 | EXP-05 form length | ✓ 35 days | Roadmap week 9 → Q2 week 1 |
| 2 | EXP-02 savings presentation | ✓ 35 days | Weeks 6–10 |
| 3 | EXP-01 hero headline (pooled) | ✓ 35 days | Weeks 6–10 |
| 4 | EXP-04 CTA language | ✓ 35 days at MDE 20 %, but shares the form-start metric and pages with EXP-01 | Q2 after EXP-01 |
| 5 | EXP-03 verifiable proof block | ✓ 56 days | Q2 |
| 6 | EXP-06 product presentation | ✗ 98 days even at MDE 30 % | First 5–8 moderated usability sessions; A/B only once /preise traffic ≥ 2× |

---

## EXP-01 — Hero headline: verifiable numbers vs. independence frame

- **Hypothesis:** Because the target homeowner is sceptical of solar sales pitches (research: trust and perceived risk are the main barriers), a headline that promises *checkable numbers* will raise lead-form starts more than an emotional independence promise. (Psychology: trust / perceived risk; message matrix rows "transparency" vs "independence".)
- **Control (live):** „Eigener Strom vom Dach. Mit Zahlen, die Sie nachrechnen können.“
- **Variant:** „Unabhängiger von steigenden Strompreisen – mit einer Anlage, die zu Ihrem Haus passt.“
- **Audience/pages:** all sessions landing on `/`, `/fuer-familien`, `/unabhaengigkeit`, `/speicher-nachruesten` (hero element only; sub-copy unchanged). Excludes returning customers and internal traffic.
- **Primary metric:** lead-form start rate = sessions with `lead_form_start` ÷ exposed sessions (baseline 5.7 % synthetic).
- **Guardrails:** qualified-lead share (grade A/B ÷ leads), bounce rate (non-inferior, margin 10 %).
- **Duration / sample:** 4,643 sessions per arm at MDE +25 % → **35 days** (≈ 284 eligible sessions/day, assumption: 60 % of sessions land on these pages).
- **Decision criteria:** shared rules. If inconclusive, keep control — it is the brand's positioning line.

## EXP-02 — Savings presentation: single figure vs. two-sided comparison

- **Hypothesis:** Showing PV-only and PV + battery side by side, including the slower payback of the battery increment, reduces the "too good to be true" reaction and increases calculator users who request a personal calculation. Risk: honesty about the battery's longer payback could lower battery interest — that is measured, not hidden. (Psychology: two-sided messages and trust; anchoring; choice architecture.)
- **Control (live):** headline result for PV + battery (€/year, payback, self-sufficiency), PV-only payback in a secondary line.
- **Variant:** two equal columns "Ohne Speicher" / "Mit Speicher" plus a row "Was der Speicher zusätzlich bringt" (example: +€334/yr, increment payback 13.5 years, 42 % → 68 % self-sufficiency, from `website/src/lib/savings.ts`).
- **Audience:** users who complete the calculator on `/preise#rechner` or a landing page.
- **Primary metric:** lead-form start among calculator completers (baseline **20 % — assumption**, not observable in synthetic data; measure 2 weeks before starting).
- **Guardrails:** share of leads with interest `pv_battery` (non-inferior, margin 20 %); lead → consultation booked.
- **Duration / sample:** 1,094 completers per arm at MDE +25 % → **35 days**.
- **Decision criteria:** shared rules. A win on the primary metric with a failed battery-interest guardrail is escalated to product/sales — it may still be the honest choice, but the revenue effect must be modelled in `financial-model/` first.

## EXP-03 — Verifiable proof block vs. none

- **Hypothesis:** A short block with *verifiable* proof — sources for every number (Verbraucherzentrale, Fraunhofer ISE, BNetzA), the published method page, and the process commitments already stated on the site (written, itemised offer; no call without the visitor choosing a slot) — increases form starts on service pages. Testimonials, ratings or install counts are **excluded until real ones exist**; a fictional company must not invent them.
- **Control:** current service page (`/solaranlagen`, `/stromspeicher`, `/energiemanagement`).
- **Variant:** proof block placed above the first CTA.
- **Primary metric:** lead-form start rate on exposed sessions (baseline 5.7 %).
- **Guardrails:** time to first CTA click (non-inferior), qualified-lead share.
- **Duration / sample:** 4,643 per arm at MDE +25 % → **56 days** (assumption: 40 % of sessions view a service page).
- **Decision criteria:** shared rules. When real customer reviews exist, re-test with them as a separate experiment.

## EXP-04 — CTA language: "Beratung buchen" vs. "Persönliche Rechnung anfordern"

- **Hypothesis:** "Beratung buchen" sounds like a sales meeting (perceived commitment, present bias); "Persönliche Rechnung anfordern" frames the next step as receiving something useful, lowering the threshold.
- **Control (live):** „Beratung buchen“ (header, hero secondary, CTA bands).
- **Variant:** „Persönliche Rechnung anfordern“ — destination and form identical.
- **Audience:** all sessions, all CTA placements (consistent per user).
- **Primary metric:** lead-form start rate (baseline 5.7 %).
- **Guardrails:** consultation booked per lead (does the softer CTA bring people who don't want a conversation?), form completion rate.
- **Duration / sample:** 7,104 per arm at MDE +20 % → **35 days**; scheduled after EXP-01 because both act on form starts on the same pages.
- **Decision criteria:** shared rules. Expect inconclusive if the true effect is ~5 % (see sample analysis §4) — a valid result.

## EXP-05 — Lead form length: 3 steps vs. 2 steps

- **Hypothesis:** Removing property type and consumption band from the form (asked in the consultation instead) raises completion (cognitive load), but may lower lead quality and therefore bookings — the guardrail decides.
- **Control (live):** 3 steps (project → house & usage → contact), `website/src/components/LeadForm.tsx`.
- **Variant:** 2 steps (project & timeline → contact). Scoring falls back to neutral points for missing fit fields; flagged `form_variant=short` so calibration stays honest.
- **Audience:** users who start the lead form (any page).
- **Primary metric:** form completion = `generate_lead` ÷ `lead_form_start` (baseline 40.2 %).
- **Guardrail:** consultations booked ÷ form starters (non-inferior, margin 20 % relative — wide because of low base rate; see limitation); spam/invalid rate.
- **Duration / sample:** 384 starters per arm at MDE +25 % → **35 days** (≈ 27 starters/day).
- **Decision criteria:** shared rules. Sample analysis shows the case this guardrail exists for: a significant completion win blocked because bookings per starter could not be shown non-inferior.

## EXP-06 — Product presentation on /preise: 3 packages vs. guided recommendation

- **Hypothesis:** Three packages with ±15 % ranges create comparison effort; a 3-question guided recommendation ("Haus, Verbrauch, Ziel → empfohlene Größe + Spanne") reduces choice overload and increases requests.
- **Control (live):** 3 package cards (`/preise`).
- **Variant:** guided recommendation, all three packages still visible underneath (no hiding of options or prices).
- **Primary metric:** lead-form start rate on `/preise` sessions (baseline 5.7 %).
- **Guardrails:** share of leads choosing the largest package (should not rise because of the default — anchoring check), qualified-lead share.
- **Duration / sample:** 3,291 per arm at MDE +30 % → **98 days** at 15 % traffic share — **not feasible in Q1**. Run 5–8 moderated usability sessions first; A/B test once `/preise` traffic has at least doubled.
- **Decision criteria:** shared rules.

---

## Limitations (summary — details in `output/sample-analysis.md` §7)

Low volume means only large effects are detectable; primary metrics are proxies for contracts that close weeks later; peeking inflates false positives from ~5 % to ~28 % (A/A simulation); consent refusals and cross-device behaviour reduce measured samples; seasonal demand (spring) limits comparability across quarters.
