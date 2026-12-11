# Customer Journey Map

> Stage conversion benchmarks are **not** included because no reliable public figures were found. The funnel rates used in `/financial-model` and `/data/synthetic` are **[ASSUMPTION]**.

| Stage | 1. Trigger & Awareness | 2. Research & Education | 3. Consideration & Comparison | 4. Consultation | 5. Decision & Contract | 6. Installation | 7. Ownership & Advocacy |
|---|---|---|---|---|---|---|---|
| **Customer goal** | "Should I even think about this?" | "Does it pay for my house?" | "Who do I trust, what exactly?" | "Is this offer right for us?" | "Am I sure?" | "Will it go smoothly?" | "Is it performing? Who else should know?" |
| **Typical triggers / questions** | Bill, neighbour's panels [S26], news on feed-in/prices | "lohnt sich photovoltaik 2026", "speicher sinnvoll?" | Offers, reviews, financing, KfW 270 | Roof suitability, sizing, battery yes/no | Partner alignment, financing approval | Dates, scaffolding, grid registration | Monitoring, savings vs. estimate |
| **Emotions** | Curious, sceptical | Overwhelmed by conflicting numbers [S12] | Distrust of sales pressure | Hopeful but wary | Anxiety (big purchase, loss aversion) | Impatience | Pride / or regret if under-performs |
| **Touchpoints** | Meta/Instagram, LinkedIn, word of mouth, local press | SEO articles, calculator, YouTube | Product & pricing pages, FAQ, comparison, email nurture | Video/on-site consultation, roof analysis | Line-item offer, contract, financing | Installer team, SMS updates, app | Monitoring app, quarterly report email, referral programme |
| **EnergiWise channel** | Paid social, organic social, referral | SEO + calculator | Search ads, retargeting, nurture emails | Booking page, consultant | Sales, CRM | Ops | CRM, referral |
| **Pain points** | Green claims feel hollow | Contradictory prices | Hidden costs, pushy calls | Upsell pressure | Fear of overpaying | Delays | No proof of savings |
| **Our intervention** | Concrete kWh & € ranges, local proof | Sourced calculator showing PV vs PV+battery | Public price ranges, "no call without booking" promise | Neutral sizing, show battery payback honestly | 14-day cooling-off clarity, no deadline pressure | Milestone tracker | Actual vs. estimate report; referral reward for both parties |
| **KPI** | Reach, CTR, CPM | Engaged sessions, calculator completions | Lead form starts/submits, CPL | Consultation booking & show rate | Close rate, CAC | Time-to-install, NPS | Referral rate, reviews, NPS |
| **GA4 events** | `page_view`, `view_promotion` | `calculator_start`, `calculator_complete`, `scroll` | `lead_form_start`, `generate_lead` | `book_consultation` | (CRM/offline) `close_convert_lead` | (CRM) | `referral_submit` |

## Moments of truth
1. **First calculator result** — must feel credible, not inflated.
2. **First contact after form** — respect chosen channel/time; reply within 1 business day.
3. **Offer review** — line items match the public price ranges.
4. **First 12-month report** — compare actual vs. estimate honestly; this becomes the referral engine.
