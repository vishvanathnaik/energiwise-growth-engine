# Interview Q&A — evidence-based answers

Every answer points to something in the repository. Where the honest answer is "I don't know yet", it says so and explains how I would find out.

---

**1. Walk me through this project in one minute.**
I picked a real market problem — selling home solar and batteries in Germany after feed-in tariffs dropped — and built the full
growth system for a fictional start-up: research, positioning, website, SEO and paid plans, CRM automation, analytics, experiments
and a financial model. It all runs locally and is tested. The data is synthetic, so the value is in the *system and the decisions
it supports*, not in claimed results. (`README.md`, `presentation/case-study.md`)

**2. Did any campaign actually run? What were the results?**
No. Nothing was launched and no money was spent; all performance numbers are synthetic and labelled. What I can show is that the
measurement and decision system works: e.g. the analytics cross-checks reconcile leads, contracts and revenue across SQL and pandas,
and the model identifies which assumption to validate first. (`reports/qa-report.md`, `analytics/metric-definitions.md`)

**3. Why position on transparency rather than price or financing?**
Research showed trust and perceived risk are the main barriers, and the large competitors already compete on financing and scale.
Transparency is defensible for a small entrant and matches the economics: once feed-in pays 7.7 ct and grid power costs ~37 ct,
the honest answer depends on self-consumption — so showing the calculation *is* the sales argument. (`research/competitor-analysis.md`, `strategy/brand-guidelines.md`)

**4. You show that a battery pays back slower than PV alone. Isn't that bad for sales?**
It may reduce some battery sales, which is why EXP-02 tests the two-sided presentation with *battery interest* as a guardrail
and escalates any trade-off to a revenue model before deciding. Overselling batteries creates cancellations, bad reviews and
legal risk under green-claims rules; trust compounds. (`experiments/experiment-backlog.md` EXP-02)

**5. How does your lead scoring work, and how do you know it's any good?**
Fit + intent + behaviour points from a JSON rule file, every point stored as a breakdown so sales and the customer can see why.
On synthetic data, grade A converts 8.0 % to contract vs 0.6 % for grade C — but that only proves internal consistency, because
I generated the data. With real data I'd recalibrate after ~300 leads using logistic regression on outcomes and compare lift by decile. (`automation/config/scoring_rules.json`, `analytics/sql/06_lead_score_calibration.sql`)

**6. What was the most important bug you found?**
The funnel query divided consultations by qualified leads — an incompatible denominator because not every consultation comes from a
qualified lead. Rates looked plausible but were wrong. I rewrote the funnel as a strict chain and moved "qualified share" to a side
metric. I later caught the same mistake in my own weekly report (paid spend ÷ *all* leads). (`analytics/sql/02_funnel.sql`, `PROJECT_STATUS.md`)

**7. Your synthetic CAC is above target. What would you do?**
The model says the gap appears after the consultation (close 14.6 % vs 25 % plan), so more ad budget would make it worse. I'd look at
offer turnaround time, offer clarity, financing friction and objection handling with sales — a marketing KPI that depends on sales
process. The break-even analysis gives the threshold: ≥ 21 % close rate meets the CAC target. (`financial-model/README.md`)

**8. How would you decide whether to increase budget from €30k to €40k?**
Compare *marginal* CAC from a budget step test with gross profit per contract, not the average CAC. In the base case €30k→€35k adds
~17 contracts/year at ~€3,600 marginal CAC — profitable but far above target — so I'd hold until close rate is validated. Also check
installation capacity: in the optimistic case it already binds at €30k. (`financial-model/output/budget_levels.csv`)

**9. How many A/B tests could this company really run?**
Few. At ~473 sessions/day only effects of ~20–25 % are detectable in five weeks; a 10 % effect on CTA copy needs ~4 months. So: bold
variants, high-baseline metrics like form completion, no overlapping tests on the same page, usability testing for low-traffic pages. (`experiments/output/power-plan.csv`)

**10. Why not just stop a test when it's significant?**
My A/A simulation: checking daily and stopping at the first p < 0.05 gives a 27.7 % false-positive rate instead of ~5 %. Fixed horizon
or a proper sequential method. (`experiments/output/sample-analysis.md` §6)

**11. How did you handle GDPR?**
Consent-gated tracking (verified: zero events before consent or after reject), data minimisation via an allow-list (tested with extra
fields), separate unticked marketing consent with double opt-in, one-click unsubscribe, retention rules that match the privacy page
(24 / 18 months), explainable scoring. I'd still have a DPO review it. (`documentation/compliance-checklist.md`)

**12. Where did you use AI, and how do you keep it honest?**
Three workflows where deterministic code does the analysis and an optional LLM only drafts commentary, constrained to the data in the
report and labelled "AI draft — verify". It's off by default, credentials are never handled by my code, and failures fall back to the
offline output. Tests mock the API, so they run without a key. (`automation/ai_workflows/`)

**13. How does a chemical engineering background help in marketing?**
Three habits transferred directly: (1) *mass balances* — I treat the funnel as a process flow where every unit must be accounted for,
which is how I caught the denominator and savings-model errors; (2) *sensitivity analysis* — knowing which parameter dominates
(close rate) before optimising the ones that are easy to change; (3) *unit and boundary discipline* — cohort vs calendar CAC is a
control-volume question. Plus domain knowledge: I can explain kWp, specific yield and self-consumption to customers and engineers.

**14. What would you do in your first 30 days with a real company like this?**
Audit tracking and CRM data quality; measure the real funnel and close rate; replace the top four model assumptions; launch or fix
Search brand + generic in two regions; set up the weekly report and budget rules; start one test (form or calculator). (`strategy/roadmap-90-day.md`)

**15. What would you do differently?**
Get real search-volume and competitor ad data early (I didn't have tool access, so I left volumes unmeasured rather than invent them),
and interview 5–10 homeowners before writing personas. The personas are research-based hypotheses with a validation plan, not interview findings.
