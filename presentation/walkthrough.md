# Detailed walkthrough (15–25 minute live demo)

For a technical or hiring-manager round where you can share your screen. Every step uses files in this repository;
commands run from the repository root. EnergiWise is fictional; all performance data is synthetic.

## 0. Before the call (5 min)

```bash
pip install -r requirements.txt
```

```bash
cd website && npm install && npm run build && PORT=3100 npm start
```

Open in tabs: `http://localhost:3100`, `analytics/dashboard/index.html`, `assets/diagrams/architecture.png`,
`financial-model/output/EnergiWise_financial_model.xlsx`, `presentation/interview-deck.html`.

## 1. Frame (1 min) — `presentation/interview-deck.html`, slides 1–2
Fictional company, synthetic data, real system. The 5× value gap between self-consumed and exported kWh (sources S06, S10).

## 2. Research → positioning (2 min)
- `research/` — market analysis with 35 sources (`research/sources.md`, each with URL, access date, "verify" flag), competitor matrix, SWOT, personas, journey.
- `strategy/` — message matrix and ethics rules (no "up to" savings, no fake scarcity), channel budgets, KPI tree, 90-day roadmap.
- Talking point: where the brief and the evidence disagreed, the evidence won (roadmap weeks 6/9, restated Q1 goal).

## 3. Website (4 min) — `http://localhost:3100`
1. Home → consent banner: nothing is tracked until consent (`website/src/lib/track.ts`). Open `/tracking-demo` to show the dataLayer events firing only after consent.
2. `/preise` → savings calculator. Change kWp and battery size; point to `/methodik` for every assumption. The same model exists in Python (`financial-model/savings_model.py`) and is tested against the TypeScript on 108 input combinations.
3. Landing pages `/fuer-familien`, `/unabhaengigkeit`, `/speicher-nachruesten` — one per persona.
4. `/beratung` → 3-step form: validation, data minimisation, explicit consent, double opt-in note. Submit with an `@example.invalid` address → `/danke`. Lead lands in `website/data/leads.jsonl`.
5. `/ratgeber` — 5 full SEO articles; `/sitemap.xml`, `/robots.txt`.

## 4. CRM and journeys (3 min)

```bash
python3 automation/demo.py
```

- `automation/output/scenario_summary.md` — four people through 60 simulated days: nurture → booking; high-intent fast lane (P1 task next business day); inactive → re-engagement → dormant; unsubscribe stops everything.
- `automation/output/priority_queue.csv` — sales task list sorted by score; every score is a visible sum (`automation/config/scoring_rules.json`).
- GDPR: DOI gating, 24-month retention, 18-month dormant erasure — each covered by a unit test (`automation/tests/test_crm.py`).
- Proposed, not connected: `automation/integrations/` (HubSpot properties, workflow spec, Make blueprint, offline-conversion file).

## 5. Paid media and content (2 min)
- `paid-media/google-ads/*.csv` — Editor-ready import (5 campaigns, 66 keywords, 49 negatives, RSAs within character limits), all **paused**.
- `paid-media/meta-ads-plan.md` + `paid-media/creatives/*.png` — audiences, concepts, rendered creatives.
- `paid-media/utm-tracking-plan.md` — naming convention + `utm_builder.py`.
- `content/content-calendar-30d.csv` and `content/campaign-concepts-and-briefs.md`.

## 6. Analytics (3 min)

```bash
python3 analytics/run_analysis.py
```

- Prints 11 reconciliation checks (all PASS): sessions ≥ form starts ≥ leads ≥ bookings ≥ contracts, spend totals, channel sums.
- Open `analytics/dashboard/index.html` (light/dark). CSVs for Looker Studio in `analytics/output/looker-studio/`.
- `analytics/ga4-measurement-plan.md` and the GTM container template — proposed, not deployed.
- Talking point: the funnel query originally mixed denominators; it is now a strict chain.

## 7. Experiments (2 min)

```bash
python3 experiments/run_sample_analysis.py
```

- `experiments/experiment-backlog.md` — 6 pre-registered specs (hypothesis, metric, guardrail, sample size, stop rule).
- `experiments/output/sample-analysis.md` — synthetic EXP-05: form completion +24.7 % (significant) but the booked-consultation guardrail fails → **do not ship**. SRM example detected. Peeking: 4.7 % vs 27.7 % false positives.

## 8. Financial model (3 min)

```bash
python3 financial-model/financial_model.py
```

- Open the Excel: change the scenario cell on the Assumptions sheet; all formulas are live.
- `financial-model/output/tornado.png` — close rate is the largest lever.
- `financial-model/output/break_even.csv` — close ≥ 21.3 % for €1,600 CAC.
- `financial-model/output/budget_levels.csv` — marginal CAC by budget step; capacity already binds at €30k in the optimistic case.

## 9. AI workflows (1 min)

```bash
python3 automation/ai_workflows/weekly_report.py
```

Deterministic first (anomalies, pacing, data-quality checks); an optional LLM step only writes commentary when an API key is configured locally, and is labelled as AI-drafted. No key is stored in the repository. See `automation/ai_workflows/README.md`.

## 10. Quality (1 min)
`reports/qa-report.md` — 45 unit tests, 29/29 E2E checks, 0 axe violations on 24 pages, reproducible data checksums, secrets and claims scan.
Close with `presentation/interview-deck.html` slide 7.

## Likely interrupts and where to jump
| Question | File |
|---|---|
| "Where do the numbers come from?" | `research/sources.md`, `financial-model/assumptions.csv` |
| "Is this real data?" | No — `data/synthetic/generate_synthetic_data.py` (seeded generator) and `documentation/data-dictionary.md` |
| "How do you score leads?" | `automation/config/scoring_rules.json`, `automation/README.md` |
| "How would you set the budget?" | `financial-model/README.md` (recommendations) |
| "What's live?" | Nothing — `documentation/integrations.md` |
