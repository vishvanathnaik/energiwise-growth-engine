# UTM Naming Convention & Campaign Tracking Plan

## 1. Rules
- **lowercase only**, words separated by **hyphens**, fields separated by **underscores** inside `utm_campaign`.
- No spaces, umlauts → ae/oe/ue/ss, no personal data in any parameter.
- Every paid/owned link uses UTMs; internal links never do (would overwrite the session source).
- Google Ads uses **auto-tagging (gclid)** + `utm_*` via final-URL suffix for cross-tool consistency.

## 2. Parameters

| Parameter | Allowed values | Example |
|---|---|---|
| `utm_source` | google, bing, meta, linkedin, youtube, newsletter, crm, referral, partner-{name} | `meta` |
| `utm_medium` | cpc, paid-social, organic-social, email, referral, video, display | `paid-social` |
| `utm_campaign` | `{objective}_{product}_{region}_{yyyymm}` | `leads_pv-speicher_bb-ber_202701` |
| `utm_content` | `{creative-id}_{format}_{variant}` | `c2-29cent_4x5_v1` |
| `utm_term` | keyword (search) or audience id (social) | `a1-family` / `{keyword}` |

**Objective** ∈ awareness, traffic, leads, retarget, nurture, referral · **Product** ∈ pv-speicher, speicher-nachruesten, ems, brand · **Region** ∈ bb-ber, hh, muc, all.

## 3. Examples

| Channel | URL |
|---|---|
| Meta prospecting A1, creative C2 | `https://energiwise.example/fuer-familien?utm_source=meta&utm_medium=paid-social&utm_campaign=leads_pv-speicher_bb-ber_202701&utm_content=c2-29cent_4x5_v1&utm_term=a1-family` |
| Google retrofit | `https://energiwise.example/speicher-nachruesten?utm_source=google&utm_medium=cpc&utm_campaign=leads_speicher-nachruesten_all_202701&utm_content=nachruesten&utm_term={keyword}` |
| Nurture email 3 | `https://energiwise.example/ratgeber/stromspeicher-lohnt-sich?utm_source=crm&utm_medium=email&utm_campaign=nurture_pv-speicher_all_202701&utm_content=e3-speicher_cta-primary` |
| Referral | `https://energiwise.example/beratung?utm_source=referral&utm_medium=referral&utm_campaign=referral_pv-speicher_all_202701&utm_content=ref-{customer_hash}` |

Generate & validate links: `python3 paid-media/utm_builder.py --source meta --medium paid-social --objective leads --product pv-speicher --region bb-ber --month 202701 --content c2-29cent_4x5_v1 --url https://energiwise.example/fuer-familien`

## 4. Data flow (source of truth)
```
Ad click ─► Landing page (utm_* captured in sessionStorage by website/src/lib/track.ts)
        ─► Lead form POST includes utm object ─► CRM lead record (utm_source/medium/campaign, gclid)
        ─► GA4 event generate_lead (with utm via session) ─► BigQuery/Looker Studio
CRM stage changes (consultation, won) ─► offline conversion import to Google Ads / Meta CAPI
```
The CRM, not the ad platform, is the source of truth for leads, consultations and revenue.

## 5. Channel grouping (GA4 custom channel group)
| Channel | Rule |
|---|---|
| Paid Search | medium = cpc AND source ∈ {google, bing} |
| Paid Social | medium = paid-social |
| Organic Social | medium = organic-social |
| Email / CRM | medium = email |
| Referral Programme | medium = referral AND campaign starts with `referral_` |
| Organic Search | GA4 default |
| Direct | GA4 default |
