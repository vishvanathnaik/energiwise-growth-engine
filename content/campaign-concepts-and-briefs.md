# Campaign Concepts & Creative Briefs

Five integrated campaigns, each mapped to a persona, a psychological mechanism (see `strategy/consumer-psychology.md`) and a measurable objective. Calendar: [`content-calendar-30d.csv`](content-calendar-30d.csv) (30 posts: 15 Instagram, 10 LinkedIn, 5 blog).

---

## Campaign 1 — "Rechnen Sie selbst" (Educational / Financial)
| | |
|---|---|
| **Objective** | Drive calculator completions (micro-conversion) as the entry to the funnel |
| **Persona** | Katrin (family planner) |
| **Insight** | Price information is contradictory across publishers (€1,000–2,800/kWp quoted) [S12] → people distrust any single number |
| **Mechanism** | Reduce cognitive overload + build trust through transparency; anchor on sourced ranges, not a headline % |
| **Key message** | "Was spart Ihr Dach wirklich? Jede Annahme sichtbar." |
| **Channels** | Meta (C1, C2), Google Search ("photovoltaik rechner"), blog pillar 1, Instagram Reel (calculator screen-recording) |
| **Deliverables** | 2 statics, 1 Reel, pillar article, calculator landing |
| **KPI** | `calculator_complete` rate ≥ 25 % of calculator page sessions [ASSUMPTION]; CPL |
| **Mandatories** | Methodology link; example labelled "Beispielrechnung"; no "bis zu" claims |

## Campaign 2 — "Ehrlich gerechnet" (Trust-building / Behavioural)
| | |
|---|---|
| **Objective** | Differentiate on candour; raise lead quality |
| **Persona** | Sabine (retrofit) & Katrin |
| **Insight** | Consumers expect sales exaggeration; admitting a weakness (battery payback ≈ 13.5 yrs in our example) increases credibility (two-sided messaging hypothesis — to be tested, EXP-02) |
| **Mechanism** | Trust / perceived-risk reduction; pratfall-style two-sided argument |
| **Key message** | "Speicher nachrüsten? Erst ehrlich rechnen." |
| **Channels** | Meta (C4), retrofit Search campaign, Instagram "5 Mythen" carousel, email nurture E3 |
| **KPI** | Lead→consultation rate vs. Campaign 1 leads; consultation show rate |
| **Mandatories** | Honest payback figure visible in creative; free check must be genuinely free |

## Campaign 3 — "Ihr Haus als Kraftwerk" (Energy independence / Identity)
| | |
|---|---|
| **Objective** | Premium system leads (PV + battery + EMS + HP/EV) |
| **Persona** | Thomas (independence optimiser) |
| **Insight** | Technical buyers fear closed ecosystems and installer incompetence more than price |
| **Mechanism** | Identity & control; risk reduction via specs |
| **Key message** | "Ein System. Gesteuert nach Sonne. Gemessen in kWh." |
| **Channels** | Reels/Stories (C3), LinkedIn carousels (Autarkie vs. Eigenverbrauch, Solarspitzengesetz), Search EMS campaign, YouTube (later) |
| **KPI** | Consultation booking rate; average deal size (CRM) |
| **Mandatories** | No "autark"/"off-grid" claims; data-access statements must match product |

## Campaign 4 — "Kein Anruf ohne Ihre Terminwahl" (Reliability / Anti-dark-pattern)
| | |
|---|---|
| **Objective** | Increase form completion among high-intent, call-averse users |
| **Persona** | All (esp. Sabine) |
| **Insight** | Fear of aggressive phone follow-up is a common reason to abandon lead forms [OBS] |
| **Mechanism** | Perceived-risk reduction; autonomy |
| **Key message** | "Sie bestimmen Kanal und Zeitpunkt." |
| **Channels** | Retargeting R2 (form abandoners), landing-page microcopy (EXP-04 CTA test), process Reel |
| **KPI** | Form completion rate (`generate_lead` / `lead_form_start`) |
| **Mandatories** | Operations must actually honour the promise (SLA in `automation/`) |

## Campaign 5 — "Nachbarschaft in Zahlen" (Social proof, data-based)
| | |
|---|---|
| **Objective** | Activate peer effects in high-density postcodes |
| **Persona** | Katrin (Brandenburg belt) |
| **Insight** | Each additional installation in a postcode raised adoption probability by 0.78 pp in Bollinger & Gillingham's US study [S26]; transferability to Germany is a hypothesis |
| **Mechanism** | Descriptive social norms |
| **Key message** | "In Ihrer PLZ sind schon X Anlagen in Betrieb." (X = **real** Marktstammdatenregister count) |
| **Channels** | Meta geo-targeted statics (C6), local landing pages, referral programme |
| **KPI** | CTR vs. non-social-proof control (EXP-03) |
| **Mandatories** | **Launch only once real registry data is pulled**; never fabricate testimonials or counts; referral rewards disclosed |

---

## Reusable creative brief template
```
Campaign / Asset ID:
Objective & KPI (incl. target and guardrail):
Persona & funnel stage:
Insight (with source or [OBS]/[ASSUMPTION] tag):
Single-minded message (≤ 10 words):
Proof points (each with source):
Psychological mechanism & ethical check (no fake urgency/scarcity/testimonials):
Mandatories (legal, brand, fictional-brand marker):
Formats & sizes:
Channel & UTM (utm_content id):
Deadline / owner / approval:
```

## Template library
| Template | Source (editable) | Rendered |
|---|---|---|
| LinkedIn stat card | `templates/src/linkedin-stat-card_1200x627.html` | `templates/linkedin-stat-card_1200x627.png` |
| Instagram carousel cover | `templates/src/instagram-carousel-cover_1080x1350.html` | `.png` |
| Instagram myth/fact slide | `templates/src/instagram-myth-slide_1080x1350.html` | `.png` |
| OG / share image | `templates/src/og-image_1200x630.html` | `.png` (also `website/public/og.png`) |
Render all: `node scripts/render_creatives.cjs`.
