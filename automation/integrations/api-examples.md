# API examples (placeholders only — nothing here is connected)

All tokens are read from environment variables at run time. Never paste a real token into this repo, a ticket or a chat.

## 1. Local website lead API (implemented, works locally)

```bash
curl -s -X POST http://localhost:3000/api/leads \
  -H 'Content-Type: application/json' \
  -d '{"firstName":"Test","email":"test@example.invalid","postcode":"10115","interest":"pv_battery","ownership":"yes",
       "propertyType":"detached","consumptionBand":"4000_6000","hasPv":"no","timeline":"0_3","contactPreference":"email",
       "privacyConsent":true,"marketingConsent":false}'
```
Returns `200` with `score`, `grade`, `segment`, `breakdown`; `422` with German field errors if invalid.

## 2. HubSpot contact upsert (proposed, not executed)

```bash
curl -s -X POST "https://api.hubapi.com/crm/v3/objects/contacts/batch/upsert" \
  -H "Authorization: Bearer ${HUBSPOT_PRIVATE_APP_TOKEN}" -H 'Content-Type: application/json' \
  -d '{"inputs":[{"idProperty":"email","id":"test@example.invalid","properties":{"firstname":"Test","zip":"10115",
       "ew_segment":"new_pv_family","ew_lead_score":"77","ew_lead_grade":"A","ew_marketing_consent":"false","ew_data_label":"SYNTHETIC"}}]}'
```
Alternative without API: import `automation/output/hubspot_contacts_import.csv` via *Contacts → Import* after creating the properties in `hubspot-properties.csv`.

## 3. Google Ads offline conversions (proposed, not executed)
Upload `automation/output/offline_conversions_google_ads.csv` in *Goals → Conversions → Uploads* (conversion action `qualified_lead` must exist first). The demo file contains SYNTHETIC GCLIDs and will be rejected by Google by design.

## 4. Unsubscribe endpoint contract (proposed)
`GET /abmelden?token=<signed-token>` → one click, no login, no "are you sure" maze; calls `CRM.unsubscribe()` and shows a confirmation. Token = HMAC(contact_id, secret from env).
