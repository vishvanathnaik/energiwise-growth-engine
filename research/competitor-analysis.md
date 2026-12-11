# Competitor Analysis

> **Method & limits.** Direct website crawling was blocked in this environment, so this analysis combines (a) sourced facts from public trade press [S16–S24], and (b) **observed category patterns** marked **[OBS]** — typical practices in German residential-solar marketing that should be confirmed with a manual site audit (checklist in §5). No competitor copy, logos or creative are reproduced. Nothing here is a claim about a competitor's performance.

## 1. Competitor set

| # | Competitor | Archetype | Why included |
|---|---|---|---|
| 1 | **Enpal** | Scaled D2C, lease-led | Named market leader [S16]; defined the "no upfront cost" proposition [S18] |
| 2 | **1KOMMA5°** | Integrated energy-system platform (acquires installers) | Named market leader [S16]; one-stop PV + storage + heat pump + EMS [S20] |
| 3 | **E.ON Solar** (E.ON Energie Deutschland) | Utility brand | Named market leader [S16]; existing energy customer base |
| 4 | **Otovo** (incl. ADAC Solar partnership) | Marketplace of local installers | Platform model, purchase/lease/rent-to-own via ADAC [S21][S22] |
| 5 | **Svea Solar** (incl. IKEA partnership) | Retail-partner distribution | Plug-in + battery kits and dynamic tariff via IKEA [S23][S24] |
| 6 | **Local Handwerk installers** (category) | Regional SME electricians/roofers | Most common alternative; fragmented market [S17] |
| — | *Zolar (cautionary case)* | Former D2C | Reported pivot to installer software after demand drop (trade press) — shows fragility of undifferentiated CAC-heavy D2C |

## 2. Competitor matrix

Scores are **qualitative analyst judgements [EST]** on a 1–5 scale, intended for hypothesis generation, not as fact.

| Dimension | Enpal | 1KOMMA5° | E.ON Solar | Otovo/ADAC | Svea/IKEA | Local installer | **EnergiWise (target)** |
|---|---|---|---|---|---|---|---|
| Core positioning | No upfront cost, all-in rental [S18] | Integrated "energy system" & EMS [S20] | Trusted utility, packages [S25] | Easiest way via vetted locals [S22] | Simple, retail-accessible [S23] | Personal, local craftsmanship | **Transparent economics + independence** |
| Financing | Lease (+ buy since 2023) [S18] | Buy / finance | Buy / finance | Buy, lease, rent-to-own [S21] | Buy (kit), tariff | Buy | Buy + KfW 270 guidance + partner loan |
| Product breadth | PV, battery, HP, wallbox, EMS | PV, battery, HP, wallbox, EMS [S20] | PV, battery, HP | PV, battery, EV charger | Plug-in, battery, tariff | PV (+ battery) | PV, battery, EMS (HP via partner, later) |
| Price transparency | 2 [OBS] | 2 [OBS] | 3 [OBS] | 3 [OBS] | 5 (retail prices) | 2 | **5 — line-item public pricing ranges** |
| Trust assets | Scale, reviews [OBS] | KfW profile, scale | Brand, awards | ADAC brand | IKEA brand | Local reputation | Sourced claims, real installer bios, open methodology |
| Acquisition (observed) | Heavy paid social/search, TV, field sales [OBS] | Paid search, content, M&A of installers | Owned base, CRM, partners | Partnerships (ADAC), search | Retail footfall, IKEA Family | Referrals, local SEO | SEO-led education + search + referrals |
| Lead capture (observed) | Multi-step qualifier funnel [OBS] | Online configurator/quote | Package selector | Address-based roof check [S22] | E-commerce checkout | Phone/email | 3-step qualifier + transparent calculator |
| Regional depth | National | National + intl. | National | National | National | Very local | 4 launch regions, hyper-local proof |

## 3. Messaging & website pattern analysis [OBS]

| Pattern | Seen across category | EnergiWise response |
|---|---|---|
| Hero promise of "€0 upfront" or big savings % | Common | Lead with *range* + assumptions, never a single headline % |
| Address/roof-check entry point | Common (Otovo-style) | Use, but show the assumptions behind the estimate |
| Generic "green/klimafreundlich" claims | Common | Avoid (EmpCo/UWG [S29]); quantify kWh and self-sufficiency instead |
| Countdown timers / "only X slots left" | Seen in category ads | **Never** (dark pattern) |
| Trust badges & review stars | Common | Show only real ones; at launch show methodology + installer credentials instead |
| Heavy phone follow-up after form | Common complaint in consumer forums [OBS] | Let the user choose channel and time; "no sales call without booking" promise |

## 4. Differentiation summary
**Gap:** Leaders compete on *convenience* (lease, one-stop) and *scale*. Nobody owns **"the honest calculator"** — transparent, sourced economics that state where a battery does *not* pay back quickly. With EmpCo in force since Sep 2026 [S29] and price confusion across publishers [S12], that position is both defensible and timely.

**EnergiWise positioning statement:** *For German homeowners who want control over their energy costs, EnergiWise is the solar-and-storage partner that shows every number before you sign — so you can decide on facts, not sales pressure.*

## 5. Manual audit checklist (to complete with live web access)
For each competitor record: hero headline · primary CTA · form steps & fields · pricing disclosure · financing options · review count/source · blog topics & cadence · Google Ads ad copy (Ads Transparency Center) · Meta ads (Meta Ad Library) · page speed (PageSpeed Insights) · schema markup · local landing pages. A spreadsheet template is at `research/competitor_audit_template.csv`; the AI workflow `automation/ai_workflows/competitor_analysis.py` structures the output.
