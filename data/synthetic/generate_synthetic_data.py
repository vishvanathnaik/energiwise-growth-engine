"""
SYNTHETIC DATA GENERATOR — EnergiWise (fictional) simulated Q1 launch, 2027-01-04 .. 2027-04-04 (13 weeks).

!! Every number produced here is SIMULATED. It is NOT measured performance of any real campaign. !!

Design: lead-level records are generated first; daily aggregates are derived from them, so every
lead/consultation/contract count reconciles exactly between tables.
Model parameters are ASSUMPTIONS chosen to sit near the planning targets in strategy/acquisition-strategy.md.
Lead qualification uses the SAME scoring rules as the website and CRM (automation/config/scoring_rules.json).
Contracts/revenue are attributed to the LEAD's date (cohort view), not the signing date.
"""
import csv
import datetime as dt
import json
import math
from pathlib import Path

import numpy as np

SEED = 20270104
rng = np.random.default_rng(SEED)
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent
RULES = json.loads((ROOT / "automation/config/scoring_rules.json").read_text())
START, DAYS = dt.date(2027, 1, 4), 91
REGIONS = {"bb-ber": 0.45, "hh": 0.25, "muc": 0.30}  # share of spend for multi-region campaigns
PLZ = {"bb-ber": ["14612", "16321", "14469", "13591", "13465", "12623", "15711"], "hh": ["22549", "21075", "22359", "25421"], "muc": ["81477", "82031", "85579", "82319"]}

# channel, campaign, regions, daily_budget, cpm, ctr, sess_per_click, cvr, profile
CAMPAIGNS = [
    ("paid_search", "ew_search_brand_de", "all", 15, 144, 0.18, 0.93, 0.09, "brand"),
    ("paid_search", "ew_search_pv-speicher_generic_bb-ber", "bb-ber", 160, 147, 0.042, 0.92, 0.030, "new_pv"),
    ("paid_search", "ew_search_pv-speicher_generic_hh-muc", "hh-muc", 120, 150, 0.040, 0.92, 0.028, "new_pv"),
    ("paid_search", "ew_search_speicher-nachruesten_all", "all", 70, 140, 0.050, 0.92, 0.034, "retrofit"),
    ("paid_search", "ew_search_ems-unabhaengigkeit_all", "all", 35, 112, 0.035, 0.92, 0.024, "ems"),
    ("paid_social", "ew_meta_prospecting_leads", "all", 135, 9.5, 0.0095, 0.80, 0.011, "social"),
    ("paid_social", "ew_meta_education_traffic", "all", 49, 7.0, 0.0140, 0.80, 0.004, "social"),
    ("paid_social", "ew_meta_retargeting", "all", 62, 14.0, 0.0120, 0.85, 0.028, "retarget"),
]
# Unpaid channels: sessions/day (ramping), lead CVR, profile. No spend, no impressions (NULL).
UNPAID = [
    ("organic_search", "organic", 25, 160, 0.018, "organic"),     # sessions ramp from 25 to 160/day (new domain)
    ("email", "nurture", 8, 30, 0.020, "nurture"),
    ("referral", "referral_programme", 0, 12, 0.080, "referral"),  # programme starts week 10
    ("direct", "(direct)", 15, 40, 0.015, "organic"),
]
PROFILES = {  # attribute distributions per traffic profile (assumptions)
    "new_pv":  dict(own=[.78, .10, .12], prop=[.60, .30, .10], cons=[.10, .32, .40, .18], pv=.08, tl=[.18, .28, .26, .28], interest=[.70, .05, .10, .15]),
    "brand":   dict(own=[.88, .08, .04], prop=[.60, .32, .08], cons=[.06, .28, .44, .22], pv=.15, tl=[.25, .30, .25, .20], interest=[.62, .13, .12, .13]),
    "retrofit":dict(own=[.95, .03, .02], prop=[.58, .36, .06], cons=[.12, .40, .34, .14], pv=.92, tl=[.20, .28, .26, .26], interest=[.05, .85, .05, .05]),
    "ems":     dict(own=[.92, .05, .03], prop=[.75, .22, .03], cons=[.02, .10, .33, .55], pv=.30, tl=[.20, .30, .26, .24], interest=[.25, .05, .62, .08]),
    "social":  dict(own=[.64, .14, .22], prop=[.52, .30, .18], cons=[.14, .38, .34, .14], pv=.12, tl=[.08, .17, .27, .48], interest=[.50, .10, .08, .32]),
    "retarget":dict(own=[.84, .10, .06], prop=[.60, .31, .09], cons=[.08, .32, .40, .20], pv=.15, tl=[.18, .28, .28, .26], interest=[.60, .14, .10, .16]),
    "organic": dict(own=[.66, .12, .22], prop=[.54, .30, .16], cons=[.12, .36, .36, .16], pv=.25, tl=[.10, .20, .28, .42], interest=[.45, .20, .10, .25]),
    "nurture": dict(own=[.86, .10, .04], prop=[.60, .32, .08], cons=[.08, .32, .40, .20], pv=.20, tl=[.16, .30, .28, .26], interest=[.58, .18, .10, .14]),
    "referral":dict(own=[.93, .05, .02], prop=[.66, .30, .04], cons=[.06, .30, .42, .22], pv=.10, tl=[.40, .32, .18, .10], interest=[.70, .12, .10, .08]),
}
OWN, PROP = ["yes", "planned", "no"], ["detached", "semi_terraced", "multi_family"]
CONS, TL = ["lt2500", "2500_4000", "4000_6000", "gt6000"], ["0_3", "3_6", "6_12", "researching"]
INTEREST = ["pv_battery", "battery_retrofit", "ems", "unsure"]
AOV = {"new_pv_family": 17500, "retrofit": 7800, "independence": 29000}  # mean contract value € (assumption, from S12 ranges)


def score(a):
    f, i = RULES["fit"], RULES["intent"]
    s = f["ownership"][a["ownership"]] + f["property_type"][a["property_type"]] + f["in_service_area"]["true" if a["in_service_area"] else "false"]
    s += f["consumption_band"][a["consumption_band"]] + i["timeline"][a["timeline"]] + i["interest"][a["interest"]] + (i["phone_provided"] if a["phone_provided"] else 0)
    return min(s, RULES["max_score"])


def grade(s):
    return next(g["grade"] for g in RULES["grades"] if s >= g["min"])


def make_lead(day, channel, campaign, region, profile, n):
    p = PROFILES[profile]
    reg = region if region in PLZ else rng.choice(list(REGIONS), p=list(REGIONS.values()))
    a = dict(
        ownership=rng.choice(OWN, p=p["own"]), property_type=rng.choice(PROP, p=p["prop"]),
        consumption_band=rng.choice(CONS, p=p["cons"]), has_pv="yes" if rng.random() < p["pv"] else "no",
        timeline=rng.choice(TL, p=p["tl"]), interest=rng.choice(INTEREST, p=p["interest"]),
        contact_preference=rng.choice(["email", "phone", "video"], p=[.45, .30, .25]),
        in_service_area=rng.random() > 0.04, marketing_consent=bool(rng.random() < 0.46),
    )
    a["phone_provided"] = a["contact_preference"] == "phone" or rng.random() < 0.15
    s = score(a)
    seg = "retrofit" if a["has_pv"] == "yes" or a["interest"] == "battery_retrofit" else "independence" if a["interest"] == "ems" or a["consumption_band"] == "gt6000" else "new_pv_family"
    # Funnel outcomes: probability rises with score (logistic) — the relationship the scoring model ASSUMES.
    p_consult = 1 / (1 + math.exp(-(s - 62) / 8)) * 0.70
    if a["ownership"] == "no":
        p_consult *= 0.1
    consult = rng.random() < p_consult
    show = consult and rng.random() < 0.86
    p_close = 0.15 + 0.004 * max(0, s - 50)
    contract = show and rng.random() < p_close
    revenue = round(float(rng.lognormal(math.log(AOV[seg]), 0.22)), 0) if contract else 0.0
    return dict(lead_id=f"SYN-L{n:05d}", lead_date=day.isoformat(), channel=channel, campaign=campaign, region=reg,
                postcode=rng.choice(PLZ[reg]), **{k: a[k] for k in ["ownership", "property_type", "consumption_band", "has_pv", "timeline", "interest", "contact_preference", "marketing_consent"]},
                phone_provided=a["phone_provided"], lead_score=s, lead_grade=grade(s), segment=seg, qualified=s >= 60,
                consultation_booked=consult, consultation_held=show, contract_signed=contract, contract_value_eur=revenue,
                days_to_contract=int(rng.integers(14, 70)) if contract else "", data_label="SYNTHETIC")


def main():
    daily, leads, n = [], [], 0
    for d in range(DAYS):
        day = START + dt.timedelta(days=d)
        week = d // 7
        learn = 1 + 0.025 * min(week, 8)          # optimisation learning curve: CVR +2.5 %/week for 8 weeks
        wkday = 0.85 if day.weekday() >= 5 else 1.05
        rows = []
        for ch, camp, regs, budget, cpm, ctr, spc, cvr, prof in CAMPAIGNS:
            if camp == "ew_meta_retargeting" and week < 2:
                continue                           # retargeting pools need ~2 weeks to build
            split = {"bb-ber": 1.0} if regs == "bb-ber" else {"hh": .45, "muc": .55} if regs == "hh-muc" else REGIONS
            for reg, share in split.items():
                spend = round(budget * share * rng.normal(1.0, 0.08), 2)
                impr = int(spend / (cpm * rng.normal(1, 0.06)) * 1000)
                clicks = int(rng.binomial(impr, ctr * rng.normal(1, 0.07)))
                sess = int(rng.binomial(clicks, spc))
                rows.append([ch, camp, reg, spend, impr, clicks, sess, cvr * learn * wkday, prof])
        for ch, camp, s0, s1, cvr, prof in UNPAID:
            if ch == "referral" and week < 9:
                continue
            base = s0 + (s1 - s0) * (d / (DAYS - 1)) ** 1.3
            for reg, share in REGIONS.items():
                sess = int(rng.poisson(max(base * share * wkday, 0.1)))
                rows.append([ch, camp, reg, None, None, None, sess, cvr * wkday, prof])
        for ch, camp, reg, spend, impr, clicks, sess, cvr, prof in rows:
            nl = int(rng.binomial(sess, min(cvr, 0.5))) if sess else 0
            day_leads = []
            for _ in range(nl):
                n += 1
                day_leads.append(make_lead(day, ch, camp, reg, prof, n))
            leads += day_leads
            calc_start = int(rng.binomial(sess, 0.22)) if sess else 0
            calc_done = int(rng.binomial(calc_start, 0.62)) if calc_start else 0
            form_start = nl + (int(rng.binomial(max(sess - nl, 0), 0.035)) if sess else 0)
            daily.append(dict(date=day.isoformat(), week_start=(START + dt.timedelta(weeks=week)).isoformat(), channel=ch, campaign=camp, region=reg,
                              spend_eur="" if spend is None else spend, impressions="" if impr is None else impr, clicks="" if clicks is None else clicks,
                              sessions=sess, calculator_starts=calc_start, calculator_completes=calc_done, lead_form_starts=form_start, leads=nl,
                              qualified_leads=sum(l["qualified"] for l in day_leads), consultations_booked=sum(l["consultation_booked"] for l in day_leads),
                              consultations_held=sum(l["consultation_held"] for l in day_leads), contracts=sum(l["contract_signed"] for l in day_leads),
                              revenue_eur=round(sum(l["contract_value_eur"] for l in day_leads), 2), data_label="SYNTHETIC"))
    # Non-media marketing costs (needed for a full CAC). Assumptions from strategy/acquisition-strategy.md.
    months = ["2027-01", "2027-02", "2027-03"]
    nonmedia = []
    for m in months:
        nonmedia += [dict(month=m, cost_type="seo_content_production", channel="organic_search", amount_eur=3600, data_label="SYNTHETIC"),
                     dict(month=m, cost_type="crm_email_tooling", channel="email", amount_eur=900, data_label="SYNTHETIC"),
                     dict(month=m, cost_type="testing_and_creative", channel="all", amount_eur=2100, data_label="SYNTHETIC")]
    ref_contracts = {m: sum(1 for l in leads if l["channel"] == "referral" and l["contract_signed"] and l["lead_date"].startswith(m)) for m in months}
    for m in months:
        nonmedia.append(dict(month=m, cost_type="referral_rewards", channel="referral", amount_eur=ref_contracts[m] * 2 * 250, data_label="SYNTHETIC"))
    for name, rows in [("SYNTHETIC_daily_marketing_performance.csv", daily), ("SYNTHETIC_leads.csv", leads), ("SYNTHETIC_non_media_costs.csv", nonmedia)]:
        with (OUT / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        print(f"{name}: {len(rows)} rows")
    spend = sum(float(r["spend_eur"] or 0) for r in daily)
    print(f"media spend €{spend:,.0f} | leads {len(leads)} | qualified {sum(l['qualified'] for l in leads)} | "
          f"consults {sum(l['consultation_booked'] for l in leads)} | contracts {sum(l['contract_signed'] for l in leads)}")


if __name__ == "__main__":
    main()
