# Integrations — implemented vs simulated vs proposed

Nothing in this project is connected to a live third-party account, and no money has been spent.

| Integration | Status | What exists | To go live |
|---|---|---|---|
| Lead capture API (`/api/leads`) | **Implemented (local)** | Validation, minimisation, scoring; writes `website/data/leads.jsonl` | Replace file write with CRM API call; add rate limiting + spam protection |
| Consent + event tracking (`lib/track.ts`) | **Implemented (local)** | dataLayer events after consent, local event log at `/tracking-demo` | Add GTM container ID; import `analytics/gtm-container-template.json` |
| GA4 | **Proposed** | Measurement plan, event/parameter spec, key events | Create property, custom dimensions, link Google Ads |
| Google Tag Manager | **Proposed (template)** | `analytics/gtm-container-template.json` (13 tags, 12 triggers, 27 variables) | Import, set IDs, preview, publish |
| Google Ads | **Proposed (import files)** | Campaigns, ad groups, keywords, negatives, RSAs as Editor CSVs — all *Paused* | Import via Google Ads Editor, set conversion actions, review budgets |
| Meta Ads | **Proposed (plan)** | Audiences, concepts, copy, creatives | Business Manager, pixel/CAPI after consent, build campaigns |
| Booking (`BookingSlots`) | **Simulated** | Demo slots, `book_consultation` event | Calendly/Cal.com or CRM meetings; webhook to CRM |
| CRM (HubSpot) | **Simulated locally** | SQLite CRM (`automation/crm.py`), import CSV, property list, workflow spec | Create properties, import, rebuild workflows |
| Automation (Make) | **Proposed (blueprint)** | `automation/integrations/make-scenario-blueprint.json` | Rebuild scenario, connect accounts in Make (never in repo) |
| E-mail delivery | **Simulated** | Outbox table + rendered HTML previews | ESP with DOI support, authenticated domain (SPF/DKIM/DMARC) |
| Offline conversions | **Proposed (file)** | `offline_conversions_google_ads.csv` (synthetic GCLIDs — rejected by Google by design) | Conversion action `qualified_lead`, scheduled upload |
| Looker Studio | **Proposed (data ready)** | 8 CSV exports in `analytics/output/looker-studio/` | Connect CSV/BigQuery, rebuild charts |
| LLM (Anthropic API) | **Optional, implemented** | `automation/ai_workflows/llm.py` — off by default, mocked in tests | `pip install anthropic`, `ant auth login` |
