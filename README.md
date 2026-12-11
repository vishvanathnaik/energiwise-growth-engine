# EnergiWise — Sustainable Energy Growth Marketing Engine

A complete, runnable growth-marketing system for **EnergiWise GmbH, a fictional German climate-tech start-up** selling
residential solar, home batteries and energy management to homeowners in Berlin, Brandenburg, Hamburg and Munich.
Goal of the system: qualified leads → consultation bookings, with transparent economics and no greenwashing.

> **Honesty notice.** The company is fictional. All performance data is **synthetic** and labelled as such. No ad campaign
> was launched, no money was spent, and no live GA4, Google Ads, Meta, HubSpot or Make account is connected. Market facts
> come from cited public sources (`research/sources.md`); planning numbers are labelled assumptions.

![Architecture](assets/diagrams/architecture.png)

## What is in here

| Folder | Content |
|---|---|
| `research/` | Market research (35 cited sources), 7 competitors + matrix, SWOT, 3 personas, customer journey |
| `strategy/` | Consumer psychology & ethics, message-testing matrix, brand guidelines, acquisition strategy (€30k/month), 90-day roadmap |
| `website/` | Next.js 16 + TypeScript + Tailwind site: 24 pages, 3 segment landing pages, savings calculator, 3-step lead form, consent-gated tracking, SEO metadata, sitemap, robots |
| `seo/` | 60 keywords (prioritised, no invented volumes), SEO strategy, 5 full articles (also rendered on the site), content briefs |
| `paid-media/` | Google Ads Editor import files (5 campaigns, 33 RSA headlines, negatives), Meta plan, creatives (PNG), UTM convention + builder |
| `content/` | 30-day calendar (30 posts), 5 campaign briefs, social templates (PNG) |
| `data/` | Synthetic dataset generator (seeded) and outputs |
| `analytics/` | GA4 measurement plan, GTM container template, 8 SQL views, metric definitions, Looker Studio CSVs, local dashboard |
| `automation/` | Local CRM (scoring, routing, 3 journeys, consent, retention), nurture e-mails, HubSpot/Make specs, AI workflows |
| `experiments/` | 6 pre-registered A/B tests, power plan, statistics module, sample analysis |
| `financial-model/` | 12-month model, 3 scenarios, sensitivity, budget levels, Excel workbook with live formulas |
| `reports/` | QA report, weekly report output |
| `presentation/`, `documentation/` | Case study, executive summary, interview deck & Q&A, data dictionary, compliance checklist, integrations |
| `assets/` | Brand assets, screenshots (website + dashboard), diagrams |

## Setup

Requirements: Node ≥ 20 (tested 22.23), npm, Python ≥ 3.11 (tested 3.13). Optional: Chromium via Playwright (screenshots, E2E QA), LibreOffice (Excel recalculation test).

```bash
pip install -r requirements.txt
```

```bash
cd website && npm install && npm run dev        # http://localhost:3000
```

Production build: `cd website && npm run build && npm start`.

Hosted demo (Vercel): import the repository with **Root Directory `website`** (framework Next.js). When `VERCEL` is set, the lead API validates and scores but stores nothing, and the site is marked `noindex` because the company is fictional. Articles are read from `seo/articles` and bundled via `outputFileTracingIncludes`.

## Commands

| Task | Command (from repo root) |
|---|---|
| Regenerate synthetic data | `python3 data/synthetic/generate_synthetic_data.py` |
| Analytics: SQL, cross-checks, Looker CSVs, dashboard | `python3 analytics/run_analysis.py` → open `analytics/dashboard/index.html` |
| CRM / journeys demo | `python3 automation/demo.py` → `automation/output/` |
| Experiments: power plan + sample analysis | `python3 experiments/run_sample_analysis.py` |
| A/B test analysis on your own CSV | `python3 experiments/ab_stats.py analyze --input <file.csv> --guardrail <col>` |
| Financial model + Excel | `python3 financial-model/financial_model.py` |
| Weekly report | `python3 automation/ai_workflows/weekly_report.py` |
| SEO brief | `python3 automation/ai_workflows/seo_content_research.py --id KW005` |
| Competitor analysis | `python3 automation/ai_workflows/competitor_analysis.py --input automation/ai_workflows/examples/competitor_observations_EXAMPLE.csv` |
| Google Ads import files | `python3 paid-media/build_google_ads.py` |
| Render creatives / templates | `node scripts/render_creatives.cjs` |
| All Python tests (45) | `for d in automation/tests experiments/tests financial-model/tests automation/ai_workflows/tests; do python3 -m unittest discover -s $d; done` |
| Website lint / types | `cd website && npm run lint && npx tsc --noEmit` |
| Website E2E QA (server running on :3100) | `BASE=http://localhost:3100 node scripts/qa_website.cjs` (optional `AXE=<path to axe.min.js>`) |

## Implemented vs simulated vs proposed

- **Implemented and tested locally:** website, lead API, consent and tracking, savings calculator, SEO articles, CRM engine, scoring, journeys logic, analytics SQL and dashboard, experiment statistics, financial model and Excel, AI workflows, all build/validation scripts.
- **Simulated:** marketing performance and leads (synthetic, seeded), e-mail sending (outbox table), consultation booking slots, time in the CRM demo.
- **Proposed (configs ready, not connected):** GA4/GTM, Google Ads, Meta Ads, HubSpot, Make, offline conversion upload, Looker Studio, scheduling. Details: `documentation/integrations.md`.

## Key assumptions (see `financial-model/assumptions.csv`)

Budget €30k/month (70 % paid media) · blended paid CPL €85 · lead→consultation 31 % · show rate 85 % · close rate 20 % ·
average contract €17.4k · gross margin 27 % (placeholder — no public source) · household savings model: 37.0 ct/kWh grid
price, 7.70 ct/kWh feed-in, €1,450/kWp, €450/kWh (sources S06, S10, S12).

## Limitations

- Synthetic data demonstrates methods, not market results; it was generated with parameters we chose.
- Market research relied on search-result summaries (direct page fetch was blocked in the build environment); each figure carries a URL and a "verify against primary source" flag.
- Search volumes and keyword difficulty were not measured (no keyword tool access) and are not invented.
- Accessibility verified with axe-core (0 violations) but not with screen readers or real devices.
- Legal texts are structural demos, not legal advice.

## Documentation

`PROJECT_STATUS.md` (build log) · `reports/qa-report.md` · `documentation/data-dictionary.md` ·
`documentation/compliance-checklist.md` · `documentation/integrations.md` · `presentation/` (case study, executive summary, deck + PDF, 5-minute speaker script, demo walkthrough, Q&A, resume bullets, asset index `portfolio-assets.md`)
