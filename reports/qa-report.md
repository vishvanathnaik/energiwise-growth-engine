# QA report — EnergiWise Growth Marketing Engine

Run date: 2026-12-11 · Environment: Linux container, Node 22.23, Python 3.13, Chromium (Playwright), LibreOffice (headless).
Everything below was executed; results are copied from the actual runs. Raw website results: `reports/qa/website-qa-results.json`.

## Summary

| Area | Checks | Result |
|---|---|---|
| Website build | ESLint, `tsc --noEmit`, `next build` (29 routes) | ✅ clean |
| Website end-to-end (Playwright, `scripts/qa_website.cjs`) | 29 checks across 24 pages, 2 viewports | ✅ 29/29 |
| Accessibility (axe-core 4, WCAG 2.1 A/AA, all 24 pages) | violations of any impact | ✅ 0 |
| Analytics pipeline (`analytics/run_analysis.py`) | 11 cross-validation checks (SQL vs pandas, funnel, reconciliation) | ✅ 11/11 |
| Dashboard (`analytics/dashboard/index.html`) | renders without page errors; filters; light/dark (stage 8) | ✅ |
| Synthetic data | regenerate → identical MD5 checksums (seeded) | ✅ reproducible |
| CRM / automation | `automation/tests` | ✅ 19/19 |
| Experiments | `experiments/tests` (incl. scipy cross-check, power simulation) | ✅ 7/7 |
| Financial model | `financial-model/tests` (TS↔Python parity on 108 inputs; Excel↔Python in LibreOffice, 3 scenarios) | ✅ 6/6 |
| AI workflows | `automation/ai_workflows/tests` (mocked LLM, no network) | ✅ 13/13 |
| Build validators | Google Ads (RSA lengths, ≥ 15 headlines), UTM self-test, keyword & calendar builders | ✅ |
| Config validity | 5 JSON configs parse; website scoring rules identical to CRM rules | ✅ |
| Repository scans | secrets patterns, private e-mail, greenwashing/pressure terms, fabricated reviews | ✅ (1 reviewed false positive) |

**Python unit tests: 45/45 pass. Website E2E: 29/29. Analytics cross-checks: 11/11.**

## Website checks (29)

Sitemap (20 URLs) · robots.txt rules · all routes 200 · unknown route 404 · no console/page errors · exactly one H1 per page ·
title + meta description (≥ 50 chars) · unique titles · `lang="de"` · images have alt · canonical on indexable pages ·
axe WCAG 2.1 A/AA · 21 internal links resolve · no horizontal overflow at 390 px · mobile menu opens and navigates ·
no analytics events before consent · reject → no events · accept → `cta_click` pushed · calculator recalculates
(battery 0 kWh → €1,142 PV-only) · empty form step shows errors · invalid e-mail + missing privacy consent blocked ·
valid submission → `/danke` with score · stored lead minimised · API: malformed JSON → 400 · non-object JSON
(`null`, `[1,2]`, `42`) → 400 · invalid lead → 422 · unknown fields (`income`, `birthday`) dropped before storage.

Screenshots (desktop 1440 × 900 and mobile 390 × 844, @2x): `assets/screenshots/website/`.

## Defects found and fixed in this QA stage

| # | Defect | Found by | Fix |
|---|---|---|---|
| 1 | API returned **500** for valid JSON that is not an object (`null`, string, array) | Playwright API test | Type guard → 400 (`website/src/app/api/leads/route.ts`) |
| 2 | Horizontal overflow on 7 pages at 390 px: long German compounds in H1 ("Energieentscheidungen"), long source URLs in articles | Mobile overflow check | `overflow-wrap`/`hyphens` on headings; `overflow-wrap:anywhere` in articles |
| 3 | 8 unlabeled disabled checkboxes (markdown task list) — axe `label`, serious | axe-core | Rendered as decorative ☐ glyph with `aria-hidden` |
| 4 | `/impressum` meta description too short (46 chars) | Metadata check | Extended |

Defects found and fixed in earlier stages are logged in `PROJECT_STATUS.md` (e.g. savings example exceeding demand,
RSA headlines > 30 chars, funnel SQL with incompatible denominator, nurture e-mails skipped before double opt-in,
weekly report dividing paid spend by all leads, Q1 contract goal infeasible due to sales lag).

Test-script corrections (not product defects): form step order in the QA script; the `/danke` score panel is a
collapsed `<details>` by design, so the test opens it as a user would.

## Repository scans

- Secrets (`sk-ant-…`, AWS keys, hard-coded API keys): none. No `.env` files. LLM credentials are resolved by the SDK at run time only.
- Private personal data of the author: none.
- Greenwashing / pressure terms: one hit reviewed and accepted — article 01 states that the EEG feed-in tariff is
  "garantiert für 20 Jahre", which is a statutory fact with source S06, not a product promise.
- Testimonials / star ratings / review counts: none anywhere in customer-facing copy (deliberate: fictional company).

## Not tested / limitations

- Real browsers beyond Chromium (Safari/Firefox), real devices and screen readers (axe catches ~30–40 % of accessibility issues; manual keyboard + NVDA/VoiceOver testing is still required).
- Lighthouse/Core Web Vitals on a real host (local production server only).
- Real GA4/GTM, Google Ads, Meta, HubSpot, Make — not connected; configs validated structurally only.
- Load testing of the lead API; the JSONL store is single-process demo storage, not production storage.
- Legal review of privacy texts and consent wording.
