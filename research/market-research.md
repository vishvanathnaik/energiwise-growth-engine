# Market Research — German Residential Solar, Storage & Energy Management

> **EnergiWise GmbH is fictional.** Facts carry a source ID from [`sources.md`](sources.md). Lines tagged **[EST]** are our estimates; **[ASSUMPTION]** are modelling inputs a real business must validate.

## 1. Executive summary

1. **The market is large but cooling.** Germany added 16.4 GW of PV in 2025 [S01], yet residential rooftop additions fell ~25 % to ~5.15 GWp [S02] and home-PV sales fell ~28 % [S03]. The easy, price-shock-driven demand of 2022–23 is gone. Growth now has to be *earned* through better economics communication and trust.
2. **Batteries are now standard, not an extra.** ~80 % of Germany's battery capacity is home storage attached to PV [S04]; 2024 saw ~580,000 new (mostly home) batteries [S05]. Home storage additions dipped 6.4 % in 2025 [S04], tracking PV.
3. **The economic logic shifted from feed-in to self-consumption.** Feed-in pays 7.70 ct/kWh (≤10 kWp, Aug 2026–Jan 2027) [S06] versus a household grid price of ~37–40 ct/kWh [S09][S10][S11]. Each self-consumed kWh is worth roughly 4–5× an exported one. The Solarspitzengesetz (no payment at negative prices; 60 % feed-in cap without smart meter) [S07] and the planned end of fixed remuneration for new systems from 2027 [S08 – draft] push further toward **storage + energy management**, which is exactly EnergiWise's offer.
4. **Prices are lower than many consumers believe.** Verbraucherzentrale NRW's offer analysis shows ~€1,010–2,090/kWp and storage ~€360–510/kWh [S12]; 0 % VAT applies [S14]. Price confusion across sources (€1,000–2,800/kWp quoted by different publishers) is itself a **trust gap** a transparent brand can fill.
5. **Regulation increases the value of honest marketing.** From 27 Sep 2026 the EmpCo Directive (implemented via the UWG) restricts generic environmental claims [S29][S30]. Brands that rely on vague "green" language carry legal risk; evidence-based communication becomes a competitive moat.
6. **The competitive field is fragmented** [S17] with scaled leaders (1KOMMA5°, Enpal, E.ON Solar) [S16] and marketplaces (Otovo) [S22]. Zolar's pivot from residential sales to installer software (reported in trade press) shows that undifferentiated, paid-media-heavy acquisition at falling demand is a fragile model.

## 2. Market data snapshot

| Metric | Value | Source | Confidence |
|---|---|---|---|
| New PV capacity Germany 2025 | 16.4 GW (BNetzA); ~17.5 GW (BSW prelim.) | S01, S02 | High |
| New residential rooftop systems ≤30 kW, 2025 | ~453,800 | S02 | Medium (incl. late-registration estimate) |
| Residential rooftop capacity added 2025 | ~5.15 GWp, −25 % y/y | S02 | Medium |
| Households with PV, end 2025 | ~4.1 million | S03 | Medium |
| Plug-in balcony systems added 2025 | ~430,000; ~0.5 GW | S01 | High |
| Home storage added 2025 | 4.19 GWh (−6.4 % y/y) | S04 | Medium (preliminary) |
| Total stationary battery capacity end 2025 | ~24 GWh | S04 | Medium |
| Household electricity price | 39.6 ct/kWh (2025 BDEW); 37.0 ct (2026 YTD) | S09, S10 | High |
| Feed-in tariff ≤10 kWp, partial feed-in | 7.70 ct/kWh (from 1 Aug 2026) | S06 | High (verify current half-year) |
| Turnkey PV price per kWp | ~€1,010–2,090 (size-dependent) | S12 | Medium (n≈70 offers) |
| Storage price per kWh (installed) | ~€360–510 | S12 | Medium |
| VAT on residential PV + storage | 0 % | S14 | High |
| Owner-occupier rate (households) | DE 41.9 %; Brandenburg 44.3 % | S27 | High |

## 3. Illustrative household economics (used across website & content)

**This is a transparent illustration, not a quote.** Formula and inputs are reproduced in `website/src/lib/savings.ts` and `financial-model/`.

| Input | Value | Basis |
|---|---|---|
| System size | 8 kWp PV + 10 kWh battery | [ASSUMPTION] typical single-family home |
| Specific yield | 950 kWh/kWp/yr (Berlin/Brandenburg/Hamburg); 1,050 (Munich) | [ASSUMPTION] typical German range; S25 shows ~1,100 in the sunniest region |
| Annual consumption | 4,500 kWh | [ASSUMPTION] 4-person household |
| Self-consumption share of generation | 25 % PV-only; 40 % with 10 kWh battery | [ASSUMPTION] planning rule-of-thumb; capped so self-consumption never exceeds demand; must be simulated per home |
| Grid price | 37.0 ct/kWh | S10 |
| Feed-in | 7.70 ct/kWh | S06 |
| Price | PV 8 × €1,450 = €11,600; battery 10 × €450 = €4,500 | [EST] mid-range of S12 |

Generation: 8 kWp × 950 = 7,600 kWh/yr.

| Scenario | Self-consumed | Exported | Avoided purchase | Feed-in | Annual benefit | Invest | Simple payback | Self-sufficiency |
|---|---|---|---|---|---|---|---|---|
| PV only | 1,900 kWh | 5,700 kWh | €703 | €439 | **€1,142** | €11,600 | 10.2 yrs | 42 % |
| PV + battery | 3,040 kWh | 4,560 kWh | €1,125 | €351 | **€1,476** | €16,100 | 10.9 yrs | 68 % |
| Battery increment | +1,140 kWh | −1,140 kWh | +€422 | −€88 | +€334 | €4,500 | 13.5 yrs | +26 pp |

Simple payback is before degradation, maintenance, price changes, inverter replacement and financing costs. Sensitivities are in `financial-model/`.

**Key insights for messaging (honest by design):**
- Each kWh moved from export to self-consumption is worth ~29 ct (37.0 − 7.70).
- On today's numbers **the battery alone pays back more slowly than the panels**. Its case rests on (a) self-sufficiency (42 % → 68 %), (b) insurance against higher future grid prices, (c) the planned end of fixed feed-in for new systems [S08], and (d) EMS / dynamic-tariff optimisation. EnergiWise says this openly instead of hiding it — it is the core of the "transparent economics" positioning.

## 4. Regional focus: Berlin, Brandenburg, Hamburg, Munich

| Region | Characteristic | Implication | Confidence |
|---|---|---|---|
| **Brandenburg** (Berlin commuter belt: Potsdam, Falkensee, Bernau, Königs Wusterhausen) | Ownership 44.3 % [S27]; many detached homes | **Primary volume market**; single-family homes, larger roofs | High for ownership, [EST] for housing mix |
| **Berlin** | Ownership ~16 % (alt. measure) [S27]; detached homes concentrated in outer districts (Spandau, Reinickendorf, Steglitz-Zehlendorf, Treptow-Köpenick, Marzahn-Hellersdorf) | Geo-target outer districts only; avoid wasting spend on renters | Medium; district list [EST] |
| **Hamburg** | State solar obligation on new build and (phased) roof renovation [S28 – dates vary by source, verify] | Trigger-based targeting: "roof renovation" content | Medium |
| **Munich & suburbs** | Bavaria ownership ~45.7 % [S27]; higher yield [ASSUMPTION]; high property values | Premium positioning; energy-management + EV + heat pump bundles | Medium |

Berlin's Solargesetz details could not be verified in this session and are marked **"to verify with Senatsverwaltung"**.

## 5. Market opportunity assessment [EST]

Top-down sizing for the four launch regions. Every step is an assumption, shown so that it can be challenged.

| Step | Value | Logic |
|---|---|---|
| Households in launch regions | ~5.1 m | [EST] Berlin ~2.0 m, Brandenburg ~1.24 m [S27], Hamburg ~1.0 m, Munich + Landkreis ~0.85 m |
| Owner-occupied single/two-family homes | ~0.95 m | [ASSUMPTION] ~18.6 % of households (low in Berlin/Hamburg, high in Brandenburg) |
| Without PV yet | ~0.76 m | [ASSUMPTION] ~20 % already have PV (national 4.1 m PV households [S03] ≈ ~25 % of ~16 m owner households) |
| Annual in-market share | ~4 % → ~30,000 households/yr | [ASSUMPTION] national ~454k residential systems/yr [S02] ÷ ~12 m candidate owner homes |
| Avg. order value | ~€19,000 (PV + battery + EMS) | [EST] from S12 |
| **Serviceable annual market (SAM)** | **≈ €570 m/yr** | 30,000 × €19,000 |
| **EnergiWise year-1 target (SOM)** | **~300 installations ≈ 1 % of SAM ≈ €5.7 m** | [ASSUMPTION] matched to installer capacity; see financial model |

## 6. SWOT (EnergiWise, fictional)

| **Strengths** | **Weaknesses** |
|---|---|
| Transparent, line-item economics (rare in category) | New brand: zero reviews, zero installed base, no social proof at launch |
| Integrated PV + battery + EMS offer aligned with the self-consumption shift | No proprietary hardware; dependent on installer partners and supply chain |
| Compliance-first claims (EmpCo-ready) | Small budget vs. VC-funded leaders |
| Regional focus enables local proof and referral density | Limited financing options at launch (no lease product) |

| **Opportunities** | **Threats** |
|---|---|
| End of fixed feed-in for new systems (planned 2027 [S08]) makes storage + EMS the core value | Demand slump (−25–28 % residential [S02][S03]) raises CAC for everyone |
| EmpCo/UWG penalises vague green claims → honest brands differentiate | Price competition from scaled players and marketplaces |
| Retrofit market: ~4.1 m PV homes [S03], many without storage or EMS | Regulatory uncertainty (feed-in reform, grid fees) delays decisions |
| Dynamic tariffs & smart meters make EMS savings tangible | Falling electricity prices (37.0 ct 2026 vs 47 ct 2023 peak [S09][S10]) weaken urgency |
| Peer effects: each installation raises local adoption probability [S26] | Installer capacity constraints and quality incidents damage trust category-wide |

## 7. Strategic implications
1. **Lead with transparent economics**, not ideology — a calculator with visible assumptions.
2. **Sell the system honestly**: panels carry the payback; battery + EMS carry independence and future-proofing as feed-in declines. Say both.
3. **Two products, two funnels**: new PV + battery (high ticket) and *battery/EMS retrofit* for the 4.1 m existing PV homes (lower ticket, faster cycle).
4. **Build local proof deliberately** (neighbourhood references, installer faces, open data from monitored systems) to activate peer effects [S26].
5. **Compliance as brand**: every claim sourced; no generic "green" language [S29].
