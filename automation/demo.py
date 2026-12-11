"""
Run the end-to-end lead-management demonstration (SYNTHETIC data, no emails are actually sent).

  python3 automation/demo.py

Scenarios simulated over 60 days (2027-01-11 .. 2027-03-12):
  S1 "new educational lead"      - Katrin-like, researching, marketing consent -> 5-email nurture, clicks, books on E5
  S2 "high-intent consultation"  - Thomas-like, 0-3 months, phone -> grade A -> sales task within 1 business day, books
  S3 "inactive lead"             - Sabine-like, consents but never engages -> re-engagement R1/R2 -> marketing paused
  S4 "unsubscribe"               - consents, unsubscribes after E2 -> remaining nurture cancelled
plus a batch of 120 synthetic leads and any real local submissions from website/data/leads.jsonl.

Outputs in automation/output/: crm.db, journey_log.csv, outbox.csv, priority_queue.csv, hubspot_contacts_import.csv,
offline_conversions_google_ads.csv, scenario_summary.md, emails/*.html (rendered previews)
"""
import csv
import datetime as dt
import html
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from crm import CRM, EMAILS, ROOT, write_csv  # noqa: E402

OUT = ROOT / "automation" / "output"
T0 = dt.datetime(2027, 1, 11, 9, 0)
rng = random.Random(42)

SCENARIOS = {
    "S1_new_educational": dict(first_name="Katrin", email="s1.katrin@example.invalid", postcode="14612", interest="pv_battery", ownership="yes",
                               property_type="detached", consumption_band="4000_6000", has_pv="no", timeline="researching", contact_preference="email",
                               privacy_consent=True, marketing_consent=True, landing_page="lp_family", utm_source="meta", utm_medium="paid-social",
                               utm_campaign="leads_pv-speicher_bb-ber_202701"),
    "S2_high_intent": dict(first_name="Thomas", email="s2.thomas@example.invalid", postcode="82031", interest="ems", ownership="yes",
                           property_type="detached", consumption_band="gt6000", has_pv="no", timeline="0_3", contact_preference="phone",
                           phone="+49 89 0000000", privacy_consent=True, marketing_consent=False, landing_page="lp_independence",
                           utm_source="google", utm_medium="cpc", utm_campaign="leads_ems_all_202701", gclid="SYNTHETIC-GCLID-0001"),
    "S3_inactive": dict(first_name="Sabine", email="s3.sabine@example.invalid", postcode="13465", interest="battery_retrofit", ownership="yes",
                        property_type="semi_terraced", consumption_band="2500_4000", has_pv="yes", timeline="6_12", contact_preference="email",
                        privacy_consent=True, marketing_consent=True, landing_page="lp_retrofit", utm_source="google", utm_medium="cpc",
                        utm_campaign="leads_speicher-nachruesten_all_202701"),
    "S4_unsubscribe": dict(first_name="Jonas", email="s4.jonas@example.invalid", postcode="22549", interest="unsure", ownership="planned",
                           property_type="semi_terraced", consumption_band="2500_4000", has_pv="no", timeline="researching", contact_preference="email",
                           privacy_consent=True, marketing_consent=True, landing_page="beratung", utm_source="organic", utm_medium="organic"),
}


def batch_leads(n=120):
    rows = list(csv.DictReader((ROOT / "data/synthetic/SYNTHETIC_leads.csv").open(encoding="utf-8")))
    sample = rng.sample(rows, n)
    for i, r in enumerate(sample):
        yield dict(first_name=f"Synth{i:03d}", email=f"synth{i:03d}@example.invalid", postcode=r["postcode"], interest=r["interest"],
                   ownership=r["ownership"], property_type=r["property_type"], consumption_band=r["consumption_band"], has_pv=r["has_pv"],
                   timeline=r["timeline"], contact_preference=r["contact_preference"], phone="+49 30 0000000" if r["phone_provided"] == "True" else None,
                   privacy_consent=True, marketing_consent=r["marketing_consent"] == "True", landing_page="synthetic_batch",
                   utm_source=r["channel"], utm_campaign=r["campaign"], gclid=f"SYNTHETIC-GCLID-B{i:03d}" if r["channel"] == "paid_search" else None)


def website_leads():
    f = ROOT / "website/data/leads.jsonl"
    if not f.exists():
        return
    for line in f.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        utm = r.get("utm") or {}
        yield dict(first_name=r["firstName"], email=r["email"], postcode=r["postcode"], interest=r["interest"], ownership=r["ownership"],
                   property_type=r["propertyType"], consumption_band=r["consumptionBand"], has_pv=r["hasPv"], timeline=r["timeline"],
                   contact_preference=r["contactPreference"], phone=r.get("phone"), privacy_consent=r["privacyConsent"],
                   marketing_consent=r["marketingConsent"], landing_page=r.get("landingPage"), utm_source=utm.get("utm_source"),
                   utm_medium=utm.get("utm_medium"), utm_campaign=utm.get("utm_campaign"))


def render_email_previews():
    d = OUT / "emails"
    d.mkdir(parents=True, exist_ok=True)
    seg_block = "Ihr Segment: Familie mit Eigenheim – wir zeigen Ihnen Varianten mit und ohne Speicher."
    for e in EMAILS["emails"]:
        body = "".join(f"<p>{html.escape(p.replace('{{first_name}}', 'Katrin').replace('{{segment_block}}', seg_block))}</p>" for p in e["body"])
        utm = f"?utm_source=crm&utm_medium=email&utm_campaign=nurture_pv-speicher_all_202701&utm_content={e['id'].lower()}_cta-primary"
        page = f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><title>{html.escape(e['subject'])}</title></head>
<body style="margin:0;background:#FAF8F3;font-family:Arial,Helvetica,sans-serif;color:#1B2430">
<span style="display:none">{html.escape(e['preheader'])}</span>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:24px">
<table role="presentation" width="600" style="max-width:600px;background:#fff;border-radius:12px" cellpadding="0" cellspacing="0">
<tr><td style="background:#0B2A3C;color:#fff;padding:20px 28px;border-radius:12px 12px 0 0;font-size:20px;font-weight:bold">Energi<span style="color:#F2A51A">Wise</span></td></tr>
<tr><td style="padding:28px;font-size:16px;line-height:1.6">
<p style="font-size:12px;color:#556270;margin:0 0 12px">{e['id']} · Tag {e['day']} · Betreff: {html.escape(e['subject'].replace('{{first_name}}', 'Katrin'))}</p>
{body}
<p style="margin:28px 0"><a href="{e['cta_url']}{utm}" style="background:#0E6B5C;color:#fff;text-decoration:none;padding:12px 22px;border-radius:8px;font-weight:bold">{html.escape(e['cta_text'])}</a></p>
<p>Viele Grüße<br>Ihr EnergiWise-Team</p></td></tr>
<tr><td style="padding:16px 28px;font-size:12px;color:#556270;border-top:1px solid #E6F0F4">
Sie erhalten diese E-Mail, weil Sie den EnergiWise-Ratgeber per Double-Opt-in abonniert haben.
<a href="https://energiwise.example/abmelden?token={{{{unsubscribe_token}}}}" style="color:#0E6B5C">Mit einem Klick abmelden</a>.
EnergiWise GmbH (fiktiv) · Musterstraße 1 · 10115 Berlin · Portfolio-Demo, keine echte Firma.</td></tr>
</table></td></tr></table></body></html>"""
        (d / f"{e['id']}.html").write_text(page, encoding="utf-8")
    return len(EMAILS["emails"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dbp = OUT / "crm.db"
    if dbp.exists():
        dbp.unlink()
    crm = CRM(dbp)
    ids = {}
    for name, payload in SCENARIOS.items():
        r = crm.capture_lead(payload, T0)
        ids[name] = r["contact_id"]
        print(f"{name:20} score={r['score']:3} grade={r['grade']} segment={r['segment']:14} -> {crm.q('SELECT journey FROM leads WHERE contact_id=?', r['contact_id'])[0]['journey']}")
    # Double opt-in confirmations (S1, S3, S4 confirm; batch: 80 % confirm)
    for n in ["S1_new_educational", "S3_inactive", "S4_unsubscribe"]:
        crm.confirm_double_opt_in(ids[n], T0 + dt.timedelta(minutes=20))
    n_batch = 0
    for i, p in enumerate(batch_leads()):
        t = T0 + dt.timedelta(hours=rng.randint(0, 24 * 14))
        try:
            r = crm.capture_lead(p, t)
            n_batch += 1
            if p["marketing_consent"] and rng.random() < 0.8:
                crm.confirm_double_opt_in(r["contact_id"], t + dt.timedelta(hours=1))
        except Exception as e:  # validation errors are reported, not fatal
            print("batch lead rejected:", e)
    n_web = 0
    for p in website_leads() or []:
        try:
            crm.capture_lead(p, T0); n_web += 1
        except Exception as e:
            print("website lead rejected:", e)

    # Scripted behaviour for scenarios
    script = {
        dt.date(2027, 1, 11): [("S2_high_intent", "pricing_page_view")],
        dt.date(2027, 1, 12): [("S2_high_intent", "book")],
        dt.date(2027, 1, 14): [("S1_new_educational", "email_click"), ("S1_new_educational", "calculator_complete")],
        dt.date(2027, 1, 15): [("S4_unsubscribe", "unsubscribe")],
        dt.date(2027, 1, 18): [("S1_new_educational", "email_click")],
        dt.date(2027, 1, 29): [("S1_new_educational", "email_click"), ("S1_new_educational", "book")],
    }
    for day in range(61):
        now = T0 + dt.timedelta(days=day)
        for who, action in script.get(now.date(), []):
            cid = ids[who]
            if action == "book":
                crm.book_consultation(cid, now + dt.timedelta(hours=2), (now + dt.timedelta(days=3)).strftime("%Y-%m-%d 17:30"))
            elif action == "unsubscribe":
                crm.unsubscribe(cid, now + dt.timedelta(hours=3))
            else:
                crm.track(cid, now + dt.timedelta(hours=1), action)
        # batch behaviour: some random engagement
        for c in crm.q("SELECT contact_id FROM leads WHERE journey='new_educational' AND contact_id LIKE 'C-%'"):
            if c["contact_id"] not in ids.values() and rng.random() < 0.01:
                crm.track(c["contact_id"], now, "email_click")
        crm.detect_inactive(now)
        crm.run_due(now + dt.timedelta(hours=8))
        crm.db.commit()
    end = T0 + dt.timedelta(days=60)
    for cid in ids.values():
        crm.rescore(cid, end)

    # ---- outputs
    log = crm.q("""SELECT a.ts, a.contact_id, c.first_name, a.type, a.detail FROM activities a JOIN contacts c USING(contact_id)
                   WHERE a.contact_id IN (%s) ORDER BY a.contact_id, a.ts""" % ",".join("?" * len(ids)), *ids.values())
    inv = {v: k for k, v in ids.items()}
    for r in log:
        r["scenario"] = inv[r["contact_id"]]
    write_csv(OUT / "journey_log.csv", log)
    write_csv(OUT / "outbox.csv", crm.q("SELECT * FROM outbox ORDER BY ts"))
    pq = crm.priority_queue()
    write_csv(OUT / "priority_queue.csv", pq)
    nh = crm.export_hubspot(OUT / "hubspot_contacts_import.csv")
    no = crm.export_offline_conversions(OUT / "offline_conversions_google_ads.csv", end)
    ne = render_email_previews()

    lines = ["# Lead-management demo — scenario summary (SYNTHETIC)", "", f"Simulation window: {T0.date()} → {end.date()} · contacts: {len(ids)} scenarios + {n_batch} synthetic batch + {n_web} local website submissions", ""]
    for name, cid in ids.items():
        lead = crm.q("SELECT * FROM leads WHERE contact_id=?", cid)[0]
        sent = [r["message_id"] for r in crm.q("SELECT message_id FROM outbox WHERE contact_id=? ORDER BY ts", cid)]
        steps = crm.q("SELECT step, status FROM journey_steps WHERE contact_id=? ORDER BY id", cid)
        lines += [f"## {name}", f"- Final: journey **{lead['journey']}**, status **{lead['status']}**, score **{lead['score']}** (grade {lead['grade']}), segment {lead['segment']}",
                  f"- Messages sent: {', '.join(sent) or '—'}", f"- Journey steps: " + ", ".join(f"{s['step']}={s['status']}" for s in steps),
                  f"- Score breakdown: " + "; ".join(f"{b['rule']} {b['points']:+d}" for b in json.loads(lead['score_breakdown'])), ""]
    grade_mix = crm.q("SELECT grade, COUNT(*) n FROM leads GROUP BY grade ORDER BY grade")
    lines += ["## Batch", "Grade mix: " + ", ".join(f"{g['grade']}={g['n']}" for g in grade_mix),
              f"Open tasks in priority queue: {len(pq)} · HubSpot import rows: {nh} · offline conversions: {no} · email previews: {ne}"]
    (OUT / "scenario_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    crm.db.commit()


if __name__ == "__main__":
    main()
