# GA4 Measurement Framework & GTM Implementation

> **Status:** Implemented as a **local working demonstration** — the website pushes GA4-shaped events into `window.dataLayer` (only after consent) and logs them for inspection at `/tracking-demo`. No GA4 property or GTM container is connected (no credentials). `gtm-container-template.json` is a starting configuration to import into a real GTM workspace after replacing `G-XXXXXXXXXX`.

## 1. Business questions → measurement
| Question | Metric | Event(s) |
|---|---|---|
| Which channels produce consultations at acceptable cost? | Cost per consultation by channel/campaign | `generate_lead`, `book_consultation` + spend import |
| Where do visitors drop out? | Funnel step rates | `lead_form_start`, `lead_form_step`, `generate_lead` |
| Does the calculator build intent? | Lead rate of calculator completers vs. non-completers | `calculator_start`, `calculator_complete` |
| Which content drives qualified leads? | Article → lead path | `article_view`, `generate_lead` (lead_grade param) |
| Do lead grades predict revenue? | Close rate by grade | offline `qualify_lead`, `close_convert_lead` |

## 2. Event specification (implemented in `website/src/lib/track.ts` and components)

| Event | Type | Trigger (where in code) | Parameters | Key event (conversion)? |
|---|---|---|---|---|
| `page_view` | Automatic (GA4 enhanced measurement) | Every page | page_location, page_title | — |
| `consent_update` | Custom | Consent banner / tracking-demo toggle | analytics_storage | — |
| `cta_click` | Custom | `TrackedLink`, header CTA | cta_location, cta_text, link_url | — |
| `view_item` | Recommended | Product pages (`ProductPage`) | item_id, item_category | — |
| `pricing_page_view` | Custom | `/preise` | — | — |
| `landing_page_view` | Custom | 3 segment LPs | landing_segment (family / independence / retrofit) | — |
| `article_view` | Custom | Ratgeber articles | article_slug, content_cluster | — |
| `calculator_start` | Custom | First slider/select interaction | calculator_type | — |
| `calculator_complete` | Custom | Pointer/key release on a slider | calculator_type, system_kwp, battery_kwh, region, estimated_annual_benefit | ✅ Micro |
| `lead_form_start` | Custom | First field interaction | form_id, form_source | — |
| `lead_form_step` | Custom | Step 1→2, 2→3 | form_id, form_step | — |
| `form_validation_error` | Custom | Failed step validation | form_id, form_step, error_fields | — |
| `generate_lead` | **Recommended** | Successful API response | form_id, form_source, lead_segment, lead_grade, value, currency | ✅ **Primary** |
| `book_consultation` | Custom | Slot selected (`BookingSlots`) | booking_slot, consultation_type, value, currency | ✅ **Primary** |
| `qualify_lead` | Recommended (offline) | CRM: score ≥ 60 or advisor qualifies | lead_id (hashed), lead_grade | ✅ (import) |
| `close_convert_lead` | Recommended (offline) | CRM: contract signed | value (contract margin), currency | ✅ (import) |
| `referral_submit` | Custom (planned) | Referral form | referrer_hash | — |
| `experiment_exposure` | Custom (planned) | First render of a tested element (see `experiments/experiment-backlog.md`) | experiment_id, variant | — |

**PII rule:** no names, emails, phone numbers or full postcodes are sent to GA4. `lead_id` is sent only as a salted hash for offline joins. UTM values are captured in sessionStorage and sent with events.

## 3. Custom dimensions & metrics (GA4 admin)
| Name | Scope | Parameter |
|---|---|---|
| Landing segment | Event | landing_segment |
| Lead segment | Event | lead_segment |
| Lead grade | Event | lead_grade |
| CTA location | Event | cta_location |
| Content cluster | Event | content_cluster |
| Form step | Event | form_step |
| Estimated annual benefit | Event (metric, €) | estimated_annual_benefit |

## 4. Funnel explorations
1. **Lead funnel (closed):** session_start → `lead_form_start` → `lead_form_step`(2) → `lead_form_step`(3) → `generate_lead` → `book_consultation`. Breakdown: session default channel group, device.
2. **Calculator assisted funnel (open):** `calculator_start` → `calculator_complete` → `lead_form_start` → `generate_lead`. Compare to users without calculator.
3. **Content path:** `article_view` → `cta_click` (cta_location starts with `article_`) → `generate_lead`.

## 5. Consent & privacy
- Consent Mode v2: default `analytics_storage`, `ad_storage`, `ad_user_data`, `ad_personalization` = **denied**; updated on banner choice. Banner offers Accept/Reject with equal prominence (no dark pattern).
- In the demo, events without consent are only logged locally (column "dataLayer ✖" on `/tracking-demo`).
- Data retention in GA4: 14 months; IP anonymisation is default in GA4; server location/processing documented in privacy notice.

## 6. GTM implementation guidance
1. Import `gtm-container-template.json` (Admin → Import container → merge). Replace the measurement ID constant `{{GA4 Measurement ID}}`.
2. Tags: *GA4 Configuration* (Google tag) on Consent Initialization + All Pages; one *GA4 Event* tag per custom event using trigger "Custom Event equals {event}" with dataLayer variables for parameters.
3. Consent: *Consent Mode – default denied* tag on "Consent Initialization – All Pages"; update via CMP.
4. QA: GTM Preview + GA4 DebugView; compare with the local log at `/tracking-demo` (identical event names and params).
5. Server-side tagging (phase 2): forward `generate_lead` to Meta CAPI and Google Ads Enhanced Conversions for Leads with hashed email — only with ad consent.

## 7. Offline conversion loop
CRM stores `gclid`/`fbclid` + UTM on lead creation → when a lead becomes qualified/won, export `qualify_lead` / `close_convert_lead` (see `automation/output/offline_conversions_google_ads.csv`) → upload to Google Ads and GA4 (Measurement Protocol). This lets bidding optimise for **qualified** leads instead of form volume.
