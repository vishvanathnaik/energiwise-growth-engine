# Compliance checklist (marketing claims, privacy, ethics)

> Portfolio design for a fictional company — **not legal advice**. Before real use: review by a data-protection officer
> and a lawyer familiar with UWG (unfair competition), the EU Green Claims rules and the German consumer-protection rules for distance contracts.

## Before publishing any claim (ad, page, post, e-mail)

| # | Check | Where it is enforced in this project |
|---|---|---|
| 1 | Every number has a source (`research/sources.md` ID) or a visible calculation (`/methodik`) | Brand guidelines §claims; SEO brief generator lists sources; prompts forbid invented numbers |
| 2 | Savings shown **with and without** battery, assumptions stated, ranges instead of single "up to" figures | Calculator, `/preise`, EXP-02 design |
| 3 | No absolute environmental claims ("klimaneutral", "100 % grün", "CO₂-frei") without specific, verifiable basis | Greenwashing register in `strategy/consumer-psychology.md`; repo scan in QA |
| 4 | No testimonials, ratings, review counts or customer numbers that do not exist | None used anywhere; EXP-03 uses verifiable proof only |
| 5 | No false urgency (countdowns, "nur heute", fake scarcity), no confirm-shaming, no pre-ticked boxes | Ethics charter; consent banner with equal-weight buttons; unticked marketing checkbox |
| 6 | Prices: state what is included, VAT status, and that offers are individual | `/preise` copy |
| 7 | Competitor comparisons only on verifiable, current facts — or not at all | Competitor matrix kept internal |
| 8 | Credit/financing ads: Meta special ad category rules if financing is advertised | `paid-media/meta-ads-plan.md` |

## Privacy (GDPR / TTDSG)

| # | Check | Implementation |
|---|---|---|
| 1 | Analytics/ads tags fire only after consent; reject is as easy as accept | `ConsentBanner`, `lib/track.ts`; verified by QA (no events before/after reject) |
| 2 | Data minimisation: only fields needed to qualify a lead; no IP / user agent stored | API allow-list; CRM `validate()`; QA test with extra fields |
| 3 | Separate, optional, unticked marketing consent + double opt-in; consent text version stored | Lead form, CRM `consents` table |
| 4 | One-click unsubscribe; stops marketing immediately; transactional mails only for booked appointments | `CRM.unsubscribe()`, tested |
| 5 | Retention: 24 months without contract; 18 months for dormant newsletter contacts; erasure on request | `apply_retention()`, `delete_contact()`, tested; privacy page §4 |
| 6 | Lead score is explainable (breakdown stored) and only prioritises follow-up — no automated decision with legal effect | Score breakdown on every lead |
| 7 | Processor agreements (CRM, e-mail, analytics), record of processing, EU data location where possible | **To do before launch** |
| 8 | Offline-conversion uploads only for users who consented to ads measurement | Proposed integration note in `automation/integrations/api-examples.md` |

## Experiments
Both arms of every A/B test must pass this checklist; no test may compare an honest variant with a manipulative one (`experiments/experiment-backlog.md`).
