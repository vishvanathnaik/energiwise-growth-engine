# Marketing automation — local CRM, scoring and nurture journeys

> **Status:** the CRM, scoring, routing, journeys and exports are **implemented and tested locally** (Python stdlib + SQLite).
> **No e-mail is sent**: messages go to an `outbox` table. HubSpot, Make and Google Ads are **not connected**; the files in
> `integrations/` are specifications and import files you can use once accounts exist. All contact data is **SYNTHETIC**
> (`@example.invalid` addresses).

## Run

```bash
python3 automation/demo.py                                 # 60-day simulation, writes automation/output/
python3 -m unittest discover -s automation/tests -v        # 19 unit tests
```

## Files

| Path | What it is |
|---|---|
| `crm.py` | CRM engine: schema, validation, data minimisation, scoring, routing, journey runner, consent, unsubscribe, inactivity, retention, exports |
| `config/scoring_rules.json` | Transparent scoring rules (the website uses an identical copy — a unit test enforces this) |
| `nurture/emails.json` | E1–E5 nurture, T1–T3 transactional, R1–R2 re-engagement (German copy, subject, preheader, CTA) |
| `demo.py` | Scenario simulation: 4 scripted people + 120 synthetic leads + any local website submissions |
| `tests/test_crm.py` | Validation, scoring, routing, DOI gating, unsubscribe, inactivity pause, retention, exports, rule-copy check |
| `integrations/` | HubSpot property list + workflow spec, Make blueprint, API examples (placeholders, no keys) |
| `output/` | Generated: `crm.db`, `journey_log.csv`, `outbox.csv`, `priority_queue.csv`, `hubspot_contacts_import.csv`, `offline_conversions_google_ads.csv`, `scenario_summary.md`, `emails/*.html` |

## Lead scoring (0–100, every point explained)

Score = **fit** (ownership, property type, service area, consumption) + **intent** (timeline, interest, phone given)
+ **behaviour** (booked consultation, calculator completed, pricing page, e-mail clicks capped, −10 after 30 days without engagement;
the inactivity penalty is not applied once a consultation is booked). Grades: **A ≥ 70, B ≥ 50, C ≥ 30, D < 30**.
The breakdown is stored with each lead (`score_breakdown`) so sales sees *why*, and so we can answer a GDPR access request
about automated assessment in plain language. The score only prioritises follow-up; it never decides whether someone gets an offer.

On the synthetic dataset, grade A leads converted to contracts at 8.0 % vs 3.7 % for B (see `analytics/sql/06_lead_score_calibration.sql`).
That is a check that the simulation is internally consistent, **not** evidence the weights work on real customers — re-calibrate after ~300 real leads.

## Routing rules

| Journey | Entry | What happens |
|---|---|---|
| **High-intent consultation** | grade A **or** consultation booked | status `sales_ready`; P1 task due **next business day** on the person's preferred channel; T2 reminder if booked; after 3 days without a booking one second attempt (P1), then back to nurture; T3 follow-up only if a consultation was booked |
| **New educational** | everything else | E1–E5 on days 0/3/7/12/18 **only with confirmed double opt-in**; grade B also gets a P2 advisor task. A booking or reaching grade A moves the lead to the high-intent journey and cancels the remaining nurture mails |
| **Inactive re-engagement** | 30 days without engagement, marketing consent confirmed, not booked | R1 (day 0), R2 (day 14). No reaction by day 28 → **marketing paused** (`dormant`). Data is kept until the retention limit, not deleted early |

Demo results (`output/scenario_summary.md`): Katrin (S1) nurture → 3 clicks + calculator → books after E4 → E5 cancelled, moved to sales;
Thomas (S2) grade A on arrival → P1 task, booked next day; Sabine (S3) received E1–E5, R1, R2, then paused; Jonas (S4) unsubscribed after E2 → E3–E5 cancelled, no re-engagement.

## GDPR & e-mail compliance by design

| Principle | Implementation |
|---|---|
| Lawful basis | Privacy notice acknowledgement for handling the enquiry (Art. 6(1)(b) pre-contractual); **separate, unticked** opt-in for the Ratgeber e-mails (Art. 6(1)(a)) |
| Double opt-in | Marketing consent stays pending until the DOI click; nurture steps wait up to 7 days, then are skipped. Consent text version is stored (`text_version`) |
| Data minimisation | `validate()` drops every field not on the allow-list; no date of birth, income or full address is collected; postcode only |
| Unsubscribe | One-click; withdraws consent, cancels pending E/R mails immediately, lead status `unsubscribed`; transactional mails about a booked appointment continue |
| No pressure tactics | No countdowns, no "only today" offers in any template; re-engagement asks whether to continue rather than escalating frequency |
| Retention | Leads without a contract: personal data erased after **24 months**; paused (dormant) newsletter contacts after **18 months** without interaction (`apply_retention`, matching the privacy notice §4), leaving a pseudonymous stub (postcode area only) for aggregate statistics. Erasure on request: `delete_contact()` |
| Exports | HubSpot/Google Ads exports exclude erased contacts; Slack alerts in the Make blueprint contain no e-mail or phone |

Legal note: this is a portfolio design, not legal advice. Before real use, a data-protection officer should review the
consent texts, the record of processing activities, processor agreements (e-mail tool, CRM) and the retention periods.

## Implemented vs simulated vs proposed

- **Implemented:** everything in `crm.py`, scenario runner, tests, CSV exports, HTML e-mail previews.
- **Simulated:** time (the runner is called per simulated day), contacts and behaviour (synthetic), e-mail delivery (outbox table).
- **Proposed:** HubSpot workflows/properties, Make scenario, Google Ads offline conversion upload, signed unsubscribe endpoint (`integrations/`).
