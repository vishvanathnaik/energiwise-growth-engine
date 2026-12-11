# Google Ads Search — Campaign Architecture

> **Not launched. No money spent.** All files are import-ready drafts (status = Paused). Budgets are planning assumptions.
> Regenerate & validate: `python3 paid-media/build_google_ads.py` (fails if any headline > 30 chars, description > 90, or < 15 headlines).

## 1. Account structure

| Campaign | Purpose | Daily budget | Bidding | Geo |
|---|---|---|---|---|
| `EW_Search_Brand_DE` | Brand protection | €15 | Target impression share 90 % | All 4 regions |
| `EW_Search_PV-Speicher_Generic_BB-BER` | Core new PV + battery demand (Katrin) | €160 | Max. conversions → tCPA €90 after 30 conversions | Berlin outer districts + Brandenburg belt |
| `EW_Search_PV-Speicher_Generic_HH-MUC` | Core demand, premium regions | €120 | Max. conversions → tCPA | Hamburg + Munich regions |
| `EW_Search_Speicher-Nachruesten_All` | Battery retrofit (Sabine) | €70 | Max. conversions | All |
| `EW_Search_EMS-Unabhaengigkeit_All` | EMS / independence (Thomas) | €35 | Max. clicks (CPC cap €4) → Max. conv. | All |
| **Total** | | **€400/day ≈ €12,160/month** | | |

Files in [`google-ads/`](google-ads): `campaigns.csv`, `keywords.csv` (66 rows), `negative-keywords.csv` (3 shared lists), `responsive-search-ads.csv`, `rsa-copy-bank.csv` (33 headlines + 8 descriptions with char counts and pillar tags).

## 2. Targeting logic
- **Location option = "Presence"** (people in the area), not "interest" — homeowners must live there.
- **Berlin**: outer districts only (higher detached-home share; ownership in Berlin overall ~16 % [S27]).
- **Language**: German. **Networks**: Search only (no Display, no Search Partners at launch).
- **Audiences (observation mode)**: in-market "home improvement", "energy & utilities"; remarketing lists (calculator users, form abandoners) with bid adjustments once lists reach 1,000 users.
- **Ad schedule**: 06:00–23:00; review hour-of-day after 4 weeks.

## 3. Keyword & match-type strategy
- Launch with **Exact + Phrase** only for control and clean search-term data.
- Introduce **Broad match** only in the `Kosten` ad groups once tCPA has ≥ 30 conversions/month (Smart Bidding needs signal).
- **Cross-negatives** route retrofit queries ("nachrüsten", "ausgefördert") away from new-PV campaigns.
- **Competitor terms**: not bid on at launch; added as negatives to generic campaigns (keeps CVR data clean, avoids trademark disputes).
- **Renter & DIY exclusion**: "balkonkraftwerk", "mieter", "selbst bauen" etc. (EnergiWise sells to owners).

## 4. Ads
- 1 RSA per ad group (+ 1 challenger after week 4), 15 headlines, 4 descriptions.
- Headline 1 pinned to the product ("Solaranlage mit Speicher" / "Speicher nachrüsten"); the rest unpinned to let Google test combinations.
- Copy pillars: Transparency (calculator, line items) · Reliability (no pressure, certified installers) · Independence · Offer (free consultation, 0 % VAT).
- **Compliance**: no "up to X % savings", no fake urgency, no generic green claims (EmpCo [S29]).
- Assets: sitelinks (Rechner, Preise, Speicher nachrüsten, Ratgeber), callouts ("0 % MwSt.", "Angebot mit Einzelposten", "Kein Anruf ohne Termin"), structured snippet (Leistungen: Solaranlage, Stromspeicher, Energiemanagement).

## 5. Conversion setup
| Conversion action | Source | Primary for bidding? | Value |
|---|---|---|---|
| `generate_lead` (form submit) | GA4 import / GTM | Yes (launch) | €1 placeholder |
| `book_consultation` | GA4 | Yes (once ≥ 30/month) | €1 placeholder |
| `qualified_lead` (score ≥ 60) | Offline import from CRM (GCLID) | Target state | Expected value = P(close) × margin |
| `calculator_complete` | GA4 | No (secondary/observation) | — |

**Target state:** bid on CRM-qualified leads via offline conversion import (GCLID stored in CRM — field `gclid` in `automation/crm_schema.sql`) so the algorithm optimises for quality, not form volume.

## 6. Optimisation cadence
Weekly: search-term mining, negatives, budget pacing. Bi-weekly: RSA asset report (replace "Low" assets). Monthly: geo & hour performance, tCPA adjustment by cost per qualified consultation (rule in `strategy/acquisition-strategy.md` §4).
