# Creative Specifications (editable)

All creatives are **HTML/CSS sources** in `paid-media/creatives/src/` and `content/templates/src/`, rendered to PNG with `node scripts/render_creatives.cjs`. Edit text between the `<!-- EDIT -->` markers or in the HTML, re-render, done. Shared tokens: `assets/brand/creative-base.css`.

| ID | File | Placement | Size | Persona | Message pillar | Hook (first 2 s / first line) | Compliance notes |
|---|---|---|---|---|---|---|---|
| C1 | `c1-rechnen-sie-selbst_1x1.png` | FB/IG feed | 1080×1080 | Katrin | Transparency | "Was spart Ihr Dach wirklich?" | Example values labelled; methodology URL in footer |
| C2 | `c2-29cent_4x5.png` | IG/FB feed | 1080×1350 | Katrin, Sabine | Transparency / economics | Two contrasting numbers | Both numbers sourced on-creative (BDEW, EEG) |
| C3 | storyboard below | Reels/Stories | 1080×1920, 15 s | Thomas | Independence | House "wakes up" at sunrise | No "autark/off-grid" claim |
| C4 | `c4-speicher-ehrlich_1x1.png` | FB feed | 1080×1080 | Sabine | Reliability / honesty | "Erst ehrlich rechnen." | States slow battery payback openly |
| C5 | `c5-einzelposten-card1_1x1.png` (+4 cards) | Carousel retargeting | 1080×1080 | All | Reliability | "Jeder Posten sichtbar." | No price claims without range |

**Fictional-brand marker:** every creative carries "Fiktive Marke" in the footer for portfolio use; remove only for a real brand.

## C3 video storyboard (15 s, 9:16, captions on — 85 %+ of feed video is watched muted is a common industry assumption, not a sourced fact)
| Sec | Visual | On-screen text | VO (optional) |
|---|---|---|---|
| 0–2 | Night house, grid icon glowing | "Ihr Haus kauft Strom." | — |
| 2–5 | Sunrise; PV panels light up amber | "Ab jetzt macht es eigenen." | "Mit Solar, Speicher …" |
| 5–9 | Energy flows: PV → battery → wallbox → heat pump (animated lines) | "Ein System. Gesteuert nach Sonne." | "… und Energiemanagement." |
| 9–12 | Dashboard with kWh values | "Gemessen in kWh – nicht in Versprechen." | — |
| 12–15 | Logo + CTA | "System planen lassen →" | "EnergiWise." |

## Sizes & safe zones
- Feed 1:1 & 4:5: keep text 80 px from edges. Stories/Reels 9:16: avoid top 250 px and bottom 340 px (UI overlays).
- LinkedIn single image 1200×627; OG image 1200×630.
- Minimum body font on creatives 20 px at 1080 width; contrast per brand palette (navy/white 14.9:1, navy/amber 7.2:1).
