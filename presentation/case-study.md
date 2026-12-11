# Case study — Building a growth marketing engine for a residential-solar start-up

**Project type:** independent portfolio project · **Company:** EnergiWise GmbH (fictional) · **Market:** German homeowners
(Berlin, Brandenburg, Hamburg, Munich) · **Products:** PV, home batteries, energy management · **Goal:** qualified leads → consultation bookings

> What this case study is and is not: it documents a system I designed and built end to end. The company is fictional,
> the performance data is synthetic, and no campaign ran. Every "result" below is either a property of the build
> (tests passed, files produced) or an output of a simulation/model whose assumptions are stated.

---

## 1. Challenge

German home solar is a high-ticket, considered purchase (e.g. ≈ €16,100 for 8 kWp + 10 kWh at mid-range prices, S12) in a market that has turned more sceptical:
home-PV sales have slowed markedly (S03), feed-in tariffs dropped to 7.70 ct/kWh for new systems from August 2026 (S06),
and well-funded players (Enpal, 1KOMMA5°, E.ON, Otovo/ADAC, Svea/IKEA) compete on financing and scale.
A new entrant needs (a) a credible reason to be chosen and (b) an acquisition engine that does not burn budget on low-quality leads.

## 2. Research (→ `research/`)

- 35 sources with URLs and access dates; each figure flagged *fact*, *estimate* or *assumption*.
- **Key economic insight:** with grid power at ~37 ct/kWh (S10) and feed-in at 7.7 ct, each self-consumed kWh is worth ~5× an exported one.
  The value proposition therefore shifted from "sell power to the grid" to "use your own power" — which is what batteries and energy management sell.
- **Honest economics:** worked example (8 kWp, 10 kWh, 4,500 kWh/yr, Berlin): PV-only €1,142/yr, 10.2-year payback; PV + battery €1,476/yr, 10.9 years.
  The battery *increment* pays back in ~13.5 years. An early version of my own model let self-consumption exceed household demand — I caught and fixed it, and the fix became a design rule (80 % autarky cap).
- 3 personas (family planner, independence-driven technician, retrofit owner with older PV), journey map, SWOT, SAM ≈ €570m/yr (estimate, method shown).

## 3. Strategy (→ `strategy/`)

- **Positioning:** "numbers you can check" — transparent price ranges, assumptions visible, savings shown with *and* without battery.
  This is white space: competitors lead on financing and scale, rarely on transparency.
- **Psychology, applied ethically:** loss aversion (rising prices) framed without fear; social proof only when verifiable (none invented);
  choice architecture (3 packages, ranges, no hidden defaults); explicit dark-pattern ban and greenwashing register.
- **Channel plan (€30k/month assumption):** Search 40 %, Meta 25 %, SEO/content 12 %, referral 8 %, testing 7 %, YouTube/LinkedIn 5 %, CRM 3 %; 90-day roadmap with weekly gates.

## 4. Execution

| Area | What was built |
|---|---|
| Website | Next.js 16/TypeScript/Tailwind, 24 pages incl. 3 persona landing pages, savings calculator, 3-step lead form with server validation and data minimisation, consent-gated tracking, SEO metadata, JSON-LD, sitemap |
| SEO | 60 keywords in 7 clusters with transparent prioritisation (volumes *not measured* rather than invented); 5 full German articles with sources; brief generator |
| Paid | Google Ads Editor files (5 campaigns, 12 ad groups, validated RSA lengths), Meta plan (audiences, 6 concepts, retargeting), rendered creatives, UTM builder |
| Content | 30-day calendar (LinkedIn, Instagram, blog), 5 campaign briefs, reusable templates |
| Analytics | GA4 plan, GTM template, synthetic dataset (986 leads), 8 SQL views, 11 automated cross-checks, Looker CSVs, local dashboard (light/dark, accessible) |
| Automation | Local CRM with explainable scoring, routing (SLA next business day for grade A), 3 journeys, double opt-in, one-click unsubscribe, 18/24-month retention, HubSpot/Make specs |
| Experiments | 6 pre-registered A/B tests with guardrails; power analysis; statistics module validated against scipy |
| Finance | 12-month model, 3 scenarios, tornado, close-rate × CPL grid, marginal-CAC budget analysis; Excel with live formulas verified against Python |
| AI workflows | Competitor scoring, SEO brief, weekly report — offline by default, optional LLM draft with labelled output and graceful failure |

## 5. Technology

Next.js 16 (App Router, cache components), React 19, Tailwind 4, TypeScript · Python 3.13 (pandas, numpy, scipy, openpyxl), SQLite ·
Playwright (E2E tests, screenshots, creative rendering) · axe-core · LibreOffice headless (spreadsheet verification) · optional Anthropic SDK.

## 6. Measurement design

- **One funnel, strict chain:** sessions → form starts → leads → consultations booked → held → contracts. Every rate divides by the previous step;
  "qualified share" is a side metric, not a funnel step. (My first SQL version mixed denominators; the cross-checks caught it.)
- **Two CAC definitions:** cohort CAC (spend ÷ contracts this period's leads eventually produce) for decisions; calendar CAC for cash timing.
- **Lead-quality guardrails** on every test, so a shorter form cannot "win" by sending sales worse leads.

## 7. What the simulations and models showed (not real results)

| Finding | Source | Consequence |
|---|---|---|
| Synthetic Q1: top of funnel on plan, CAC €1,999 vs €1,600 target; gap created *after* the consultation (close 14.6 % vs 25 % plan) | `analytics/` | Diagnose sales process before buying more leads |
| Close rate is the single most influential driver (€336k–€883k contribution swing) | Tornado | Validate it first (first 100 held consultations) |
| CAC target needs close ≥ 21 %; marketing break-even ≥ 7 % | Break-even | Clear go/no-go thresholds |
| "60 contracts in Q1" impossible within Q1 due to ~1-month sales lag (≈ 29 in-quarter) | Model | Goal restated: 240 consultations + ≥ 45 contracts from Q1 leads by end of Q2 |
| At ~473 sessions/day only effects ≥ 20–25 % are detectable in ≤ 5 weeks | Power plan | Bold tests only; usability testing first for /preise |
| Peeking daily inflates false positives from 4.7 % to 27.7 % | A/A simulation | Fixed horizons, pre-registration |
| Grade A leads convert 8.0 % vs 0.6 % for grade C (synthetic) | Score calibration | Internally consistent; must be re-calibrated on ~300 real leads |

## 8. Quality

45 Python unit tests, 29 end-to-end website checks, 0 axe WCAG 2.1 A/AA violations, byte-identical data regeneration,
repository scans for secrets, greenwashing terms and fabricated reviews. Defects found and fixed are logged in `PROJECT_STATUS.md` and `reports/qa-report.md`.

## 9. Recommendations for a real launch

1. Replace the four highest-impact assumptions with data in this order: close rate, gross margin, lead→consultation, CPL.
2. Launch Search first (brand + generic PV/battery in 2 regions), Meta for retargeting; hold-out test for Meta in month 3.
3. Connect the CRM before scaling spend; upload qualified-lead offline conversions so bidding optimises for quality, not form fills.
4. Scale budget only while **marginal** CAC < gross profit per contract ÷ 1.5, and never beyond installation capacity.
5. Fill the competitor audit from live sources; collect real reviews before any social-proof claim.

## 10. Lessons learned

- **Conservation checks catch bad models.** Treating the funnel like a process flow — every unit accounted for between stages — found three of the most important bugs (savings > demand, mixed denominators, paid spend ÷ all leads).
- **The plan should change when the model disagrees with it.** The Q1 goal and test schedule were revised from evidence, and the revisions are documented.
- **Honesty is a constraint that improves design.** Without fake testimonials the proof strategy had to become verifiable (sources, method page, written offers) — which is also the positioning.
- **Offline-first AI.** Deterministic logic does the work; the language model only drafts commentary that is labelled and optional. That makes the workflows testable and cheap.
