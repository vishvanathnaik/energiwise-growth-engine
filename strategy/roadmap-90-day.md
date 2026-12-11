# 90-Day Marketing Roadmap (13 weeks)

> Planned execution for a fictional launch. Owners are roles, not people. "Gate" = go/no-go check before the next phase.

## Phase 1 — Foundations (Weeks 1–4)

| Week | Priorities | Deliverables | Owner | Success check |
|---|---|---|---|---|
| 1 | Tracking & compliance first | GA4 property, GTM container, consent banner (TCF/CMP), event spec live on staging; Impressum & Datenschutz; CRM pipeline stages | Marketing Ops | All 12 events fire in GTM preview; consent mode v2 respected |
| 2 | Website launch + calculator | Home, product, pricing, FAQ, 3 landing pages; calculator methodology page; Search Console & sitemap submitted | Web / Content | Lighthouse a11y ≥ 95; forms validated; 0 console errors |
| 3 | Search launch (low budget) | Brand + Solar/Battery generic + Retrofit campaigns at 50 % budget; negatives list v1 | Performance | Search-terms review; ≥ 85 % relevant queries |
| 4 | Nurture & content engine | 5-email nurture live; first 2 SEO pillar articles; LinkedIn + Instagram profiles with 6 posts | CRM / Content | Nurture test sends pass; unsubscribe works |
| **Gate 1** | Tracking verified end-to-end (ad click → GA4 → CRM) | | | Lead source populated on ≥ 95 % of CRM leads |

## Phase 2 — Launch & learn (Weeks 5–8)

| Week | Priorities | Deliverables | Owner | Success check |
|---|---|---|---|---|
| 5 | Meta launch | 3 audience segments × 2 creatives; retargeting pool building | Performance | CPM, CTR baselines recorded |
| 6 | First A/B tests | EXP-01 hero headline pooled across home + 3 segment landing pages (≈ 5 weeks at +25 % MDE) and EXP-02 savings presentation in the calculator (≈ 5 weeks) — see `experiments/experiment-backlog.md` | Growth | Sample-size plan met before reading; no peeking |
| 7 | SEO cluster 1 complete | Articles 3–5 published; internal linking; FAQ schema | SEO | All pages indexed |
| 8 | First optimisation cycle | Budget re-allocation by cost per qualified consultation; negatives v2; creative refresh | Performance | CPQC trend vs. week 5 |
| **Gate 2** | ≥ 80 qualified consultations; CPQC within 1.3× plan | | | Otherwise: pause scaling, fix funnel step with largest drop |

## Phase 3 — Optimise & scale (Weeks 9–13)

| Week | Priorities | Deliverables | Owner | Success check |
|---|---|---|---|---|
| 9 | Form-length test & lead scoring calibration | EXP-05 form test (≈ 5 weeks, runs into Q2); recalibrate scoring weights with first closed deals | Growth / Sales Ops | Score ≥ 60 cohort closes ≥ 2× score < 40 cohort |
| 10 | Referral programme launch | Two-sided reward, referral landing page, tracking | CRM | First referrals logged |
| 11 | Retrofit push | Dedicated Sabine campaign + email to calculator users with existing PV | Performance / CRM | Retrofit CPL vs. new-build CPL |
| 12 | Incrementality | Meta geo hold-out (Brandenburg postcodes) design & start | Analytics | Test pre-registered |
| 13 | Quarterly review | QBR deck: channel ROI, funnel, test learnings, Q2 budget plan | Growth Lead | Decision on Q2 allocation |

## Recurring cadence
- **Daily:** spend pacing & anomaly check (automated report, `/automation/ai_workflows/weekly_report.py`).
- **Weekly (Mon):** performance review, search-term mining, lead-quality feedback from sales.
- **Bi-weekly:** content calendar sync, creative refresh.
- **Monthly:** funnel deep-dive, experiment readouts, budget re-allocation.
