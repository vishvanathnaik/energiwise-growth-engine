# Meta Ads (Facebook & Instagram) — Campaign Plan

> **Not launched.** Creatives in `paid-media/creatives/` are original mock-ups (SVG/PNG) — no stock photos, no real customers. Budget: €7,500/month planning assumption (A-03).

## 1. Campaign structure

| Campaign | Objective | Budget share | Optimisation event | Audiences |
|---|---|---|---|---|
| `EW_Meta_Prospecting_Leads` | Leads (website) | 55 % | `generate_lead` (pixel/CAPI) | A1, A2, A3 |
| `EW_Meta_Education_Traffic` | Traffic → calculator | 20 % | Landing page views → switch to `calculator_complete` when ≥ 50/week | A1, A3 |
| `EW_Meta_Retargeting` | Leads | 25 % | `generate_lead` | R1–R3 |

**Special Ad Category check:** Solar/energy offers are generally not a special ad category (housing/credit/employment). However, **any ad promoting financing (e.g. KfW loan guidance) could fall under "Credit"** → keep financing out of ad copy or run those ads in the Credit category with restricted targeting.

## 2. Audience segments

| ID | Segment | Persona | Definition | Exclusions |
|---|---|---|---|---|
| **A1** | Family homeowners, Berlin-Brandenburg belt | Katrin | Age 32–50; geo: Brandenburg Berlin-belt postcodes + Berlin outer districts (radius pins); interests: Home improvement, Homeowners-related, Parenting; Advantage+ audience with these as suggestions | Existing leads (CRM list), employees |
| **A2** | Tech-oriented homeowners, Munich & Hamburg | Thomas | Age 38–60; geo: Landkreis München, Hamburg outskirts; interests: Electric vehicles, Heat pumps, Smart home, Engineering | Existing leads |
| **A3** | Established homeowners 55+, all regions | Sabine | Age 55–75; interests: Solar energy, Gardening, Local news; Facebook-heavy placement | Existing leads |
| **R1** | Calculator users (no lead) | All | Website custom audience `calculator_complete` 30 days | Leads |
| **R2** | Form abandoners | All | `lead_form_start` without `generate_lead`, 14 days | Leads |
| **R3** | Article readers | All | `article_view` ≥ 2, 60 days | Leads, R1, R2 |
| **LAL** (month 3+) | Lookalike 1–3 % of qualified leads | All | Seed: CRM leads with score ≥ 60 (hashed, consented only) | — |

All website audiences are built **only from users who granted marketing consent** (consent mode v2).

## 3. Creative concepts (6 ads)

| # | Concept | Audience | Format | Visual | Primary text (DE) | Headline | CTA |
|---|---|---|---|---|---|---|---|
| C1 | **"Rechnen Sie selbst"** | A1 | 1:1 static | Calculator UI mock with sliders, amber result card | Was spart Ihr Dach wirklich? Unser Rechner zeigt jede Annahme – Strompreis, Ertrag, Speicher. Sie ändern die Zahlen, wir zeigen den Rechenweg. Für Eigenheime in Berlin & Brandenburg. | Ihre Ersparnis – offen gerechnet | Mehr dazu |
| C2 | **"29 Cent Unterschied"** | A1, A3 | 4:5 static | Two big numbers: 37,0 ct vs 7,70 ct | Netzstrom kostet im Schnitt 37,0 ct/kWh (BDEW 2026), Einspeisung bringt 7,70 ct. Deshalb zählt heute vor allem: Strom selbst nutzen. Wie viel das bei Ihnen ist, sehen Sie in 2 Minuten. | Selbst nutzen statt einspeisen | Mehr dazu |
| C3 | **"Ihr Haus als Kraftwerk"** | A2 | 9:16 video storyboard (15 s) | Animated house: PV → battery → wallbox → heat pump | PV, Speicher, Wärmepumpe und E-Auto – als ein System geplant. Mit Datenblättern vor Vertrag und Monitoring in kWh. | Energie-System statt Einzelteile | Angebot anfordern |
| C4 | **"Speicher ehrlich gerechnet"** | A3 | 1:1 static | Battery illustration, "13,5 Jahre" honest label | Ein Speicher erhöht Ihre Eigenversorgung deutlich – rechnet sich allein aber langsamer als die Module. Wir sagen Ihnen offen, wann er sich lohnt. Kostenloser Check für bestehende Anlagen. | Speicher nachrüsten? Erst prüfen. | Mehr dazu |
| C5 | **"Angebot mit Einzelposten"** | R1, R2 | Carousel (5 cards) | Line items: Module, Wechselrichter, Speicher, Gerüst, Zählerschrank | Keine versteckten Kosten: Jeder Posten steht einzeln im Angebot. Ihre Beratung dauert 30 Minuten – zu Ihrem Wunschtermin. | Jeder Posten sichtbar | Termin buchen |
| C6 | **"Nachbarschaft"** *(only with real data)* | A1 | 1:1 static | Postcode map with **real** MaStR registry counts | In Ihrer Postleitzahl sind laut Marktstammdatenregister bereits X Solaranlagen in Betrieb. *(X = actual registry count, refreshed monthly)* | Viele Nachbarn nutzen schon Solar | Mehr dazu |

Mock-ups: `paid-media/creatives/*.png` (C1, C2, C4, C5 card 1). Editable specs: `paid-media/creatives/creative-specs.md`.

## 4. Retargeting logic
```
Visit ─► article_view ≥2 ──► R3: educational ad (C2) 60 d, freq cap 2/week
     └► calculator_complete ─► R1: proof + booking (C5) 30 d, freq cap 3/week
     └► lead_form_start, no lead ─► R2: reassurance ("Kein Anruf ohne Terminwahl") 14 d, freq cap 3/week
Lead ─► exclude from all prospecting/retargeting; hand over to email nurture (automation/)
```

## 5. Measurement
- Meta Pixel + Conversions API (server-side, deduplicated by `event_id`) — **only after consent**.
- Compare Meta-reported vs. GA4 vs. CRM-sourced leads weekly; expect over-attribution in platform reporting.
- Month 3: geo hold-out test (pause Meta in matched Brandenburg postcodes) to estimate incrementality.

## 6. Creative rules
Original illustrations/photos of real installs only; no stock "happy family"; no countdowns; no "bis zu X % sparen"; every number has a source footnote on the landing page; Sie-form.
