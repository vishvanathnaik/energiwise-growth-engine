# PROJECT_STATUS — EnergiWise Sustainable Energy Growth Marketing Engine

> EnergiWise GmbH is a **FICTIONAL** company created for a portfolio project. All performance data is **SYNTHETIC**.

Last updated: 2026-12-11

## Execution plan

| # | Stage | Output folder | Status |
|---|-------|---------------|--------|
| 0 | Environment inspection, architecture, git init | `/` | ✅ Done |
| 1 | Market & customer research | `/research` | ✅ Done |
| 2 | Consumer psychology & messaging | `/strategy` | ✅ Done |
| 3 | Brand & digital strategy, 90-day roadmap | `/strategy`, `/assets/brand` | ✅ Done |
| 4 | Website (Next.js + TS + Tailwind) | `/website` | ✅ Built (29 routes); full QA in stage 13 |
| 5 | SEO engine (keywords, articles, technical) | `/seo` | ✅ Done (60 keywords, 5 articles) |
| 6 | Paid acquisition (Google + Meta) | `/paid-media` | ✅ Done (not launched) |
| 7 | Content & social | `/content` | ✅ Done (30 posts, 5 briefs) |
| 8 | Analytics (GA4 plan, synthetic data, SQL, dashboard) | `/analytics`, `/data` | ✅ Done (11/11 cross-checks pass) |
| 9 | Marketing automation (local CRM, scoring, nurture) | `/automation` | ✅ Done (19/19 tests, 3+1 journeys demoed) |
| 10 | Experimentation (6 A/B tests + analysis) | `/experiments` | ✅ Done (6 specs, power plan, 7/7 stats tests) |
| 11 | Financial model & scenarios | `/financial-model` | ✅ Done (3 scenarios, Excel with live formulas, 6/6 tests) |
| 12 | AI-assisted workflows | `/automation/ai_workflows` | ✅ Done (3 workflows, 13/13 tests, offline-first) |
| 13 | QA (website, scripts, data) | `/reports` | ✅ Done (29/29 E2E, 0 axe violations, 45/45 unit tests) |
| 14 | Portfolio: case study, deck, interview prep | `/presentation`, `/documentation` | ✅ Done (case study, 7-slide deck + PDF, talk track, walkthrough, Q&A, resume bullets) |

## Environment findings
- Node 22, npm 10, Python 3.13 (pandas, numpy, openpyxl available), git 2.43.
- npm / PyPI registries reachable → Next.js website and scipy can be installed.
- Direct HTTP fetch of public websites is **blocked** by the sandbox network policy; a web *search* tool is available. Research therefore relies on search-result summaries of public sources. Every figure is cited with URL and access date and flagged "verify against primary source".
- No credentials for Google Ads, Meta, GA4, HubSpot, Make or any LLM API → all integrations are delivered as **local working demonstrations + importable configs**. Nothing is live.

## Log
- 2026-12-10 — Project initialised, research searches completed (17 sources captured).
- 2026-12-11 — Stages 1–7 complete. Website builds clean (tsc, eslint, next build). Bugs found & fixed: savings example exceeded demand (research §3); 4 RSA headlines >30 chars (caught by validator); creative renderer parsed aspect ratio as pixel size.
- 2026-12-11 — Stage 8 complete: synthetic dataset (986 leads, 39 contracts), 8 SQL views, Looker CSVs, local dashboard (light/dark), GA4 plan, GTM template. Funnel SQL rewritten as a strict chain after finding an incompatible denominator.
- 2026-12-11 — Stage 9 complete: local CRM + scoring + routing + nurture/re-engagement + exports. Bugs found by tests/demo & fixed: nurture mails were skipped permanently if the runner ran before the DOI click (now wait ≤7 days); booked leads got an inactivity penalty; unsubscribed leads entered the re-engagement journey; T3 sent without a booking; dormant-contact deletion (18 months, promised in privacy notice) was missing.
- 2026-12-11 — Stage 10 complete: 6 pre-registered test specs, power plan from synthetic baselines, stats module (SRM, z-test, CIs, non-inferiority guardrails, peeking simulation) validated against scipy chi-square and by power simulation. Finding: at Q1 traffic only ≥ 20–25 % effects are detectable in ≤ 5 weeks → roadmap weeks 6/9 adjusted (EXP-01 pooled across entry pages); EXP-06 moved to usability testing first. Added `experiment_exposure` to GA4 plan.
- 2026-12-11 — Stage 11 complete: assumption register (16 inputs with validation plan), 12-month model, tornado, close×CPL grid, budget levels with marginal CAC, Excel workbook with live formulas (verified in LibreOffice vs Python for all scenarios), Python twin of website savings model (verified against the TypeScript on 108 input combinations). Findings: Q1 contract goal infeasible within Q1 due to sales lag → goal restated in acquisition strategy; CAC target needs close rate ≥ 21 %; capacity binds in optimistic case.
- 2026-12-11 — Stage 12 complete: competitor analysis, SEO content brief, weekly report — deterministic offline logic + optional Anthropic SDK step (mocked in tests, never required). Bugs caught: weekly report first computed paid spend ÷ all leads (fixed to paid ÷ paid); SEO script crashed when --out was outside the repo.
- 2026-12-11 — Stage 13 complete: Playwright E2E (29 checks, 24 pages, 2 viewports), axe-core WCAG 2.1 AA (0 violations), full Python regression, reproducibility (identical checksums), secrets/claims scan. Fixed: API 500 on non-object JSON, mobile overflow on 7 pages, unlabeled checkboxes in articles, short meta description. README, requirements.txt, data dictionary, compliance checklist, integrations doc, architecture diagram written.
- 2026-12-11 — Stage 14 complete: case study, executive summary, 7-slide interview deck (HTML, PNG, PDF; rendered and checked visually), 5-minute speaker script, live-demo walkthrough, portfolio asset index, 15 interview Q&As, 3 resume-bullet options (all labelled as a portfolio project; no invented results). QA leads removed from `website/data/leads.jsonl`; CRM demo re-run (19/19 tests). **All 14 stages done.** Nothing committed or deployed; no campaign launched; no money spent.
