"""Build the keyword universe CSV with a transparent prioritisation score.

No search-volume or keyword-difficulty data was available (no Keyword Planner / Ahrefs / Semrush access).
Columns `relative_demand_est` and `competition_est` are ANALYST ESTIMATES (low/medium/high) based on
topic breadth and the type of sites expected to rank (publishers, utilities, scaled installers).
They MUST be replaced with measured data before budget decisions.
"""
import csv
from pathlib import Path

# keyword, intent, funnel, cluster, landing_page, demand_est, competition_est, business_fit(1-3), persona
K = [
# Cluster: Wirtschaftlichkeit (pillar: /ratgeber/solaranlage-kosten-wirtschaftlichkeit-2026)
("lohnt sich photovoltaik 2026","informational","MOFU","Wirtschaftlichkeit","/ratgeber/solaranlage-kosten-wirtschaftlichkeit-2026","high","high",3,"Katrin"),
("photovoltaik kosten einfamilienhaus","commercial","MOFU","Wirtschaftlichkeit","/preise","high","high",3,"Katrin"),
("pv anlage kosten pro kwp","informational","MOFU","Wirtschaftlichkeit","/ratgeber/solaranlage-kosten-wirtschaftlichkeit-2026","medium","high",3,"Katrin"),
("solaranlage amortisation berechnen","informational","MOFU","Wirtschaftlichkeit","/preise#rechner","medium","medium",3,"Katrin"),
("photovoltaik rechner","transactional","MOFU","Wirtschaftlichkeit","/preise#rechner","high","high",3,"Katrin"),
("solaranlage mit speicher kosten","commercial","MOFU","Wirtschaftlichkeit","/preise","high","high",3,"Katrin"),
("einspeisevergütung 2026","informational","TOFU","Wirtschaftlichkeit","/ratgeber/solaranlage-kosten-wirtschaftlichkeit-2026","high","medium",2,"All"),
("einspeisevergütung abschaffung 2027","informational","TOFU","Wirtschaftlichkeit","/ratgeber/solaranlage-kosten-wirtschaftlichkeit-2026","medium","medium",2,"All"),
("pv anlage mehrwertsteuer 0 prozent","informational","MOFU","Wirtschaftlichkeit","/faq","medium","medium",2,"Katrin"),
("kfw 270 photovoltaik","informational","MOFU","Wirtschaftlichkeit","/preise","medium","medium",2,"Katrin"),
("photovoltaik finanzieren","commercial","MOFU","Wirtschaftlichkeit","/preise","medium","high",2,"Katrin"),
("solaranlage 8 kwp kosten","commercial","BOFU","Wirtschaftlichkeit","/preise","low","medium",3,"Katrin"),
("photovoltaik eigenverbrauch berechnen","informational","MOFU","Wirtschaftlichkeit","/preise#rechner","low","medium",3,"Katrin"),
("solarspitzengesetz einfach erklärt","informational","TOFU","Wirtschaftlichkeit","/ratgeber/energieunabhaengigkeit-eigenheim","medium","medium",2,"Thomas"),
# Cluster: Stromspeicher
("lohnt sich ein stromspeicher","informational","MOFU","Stromspeicher","/ratgeber/stromspeicher-lohnt-sich","high","high",3,"Katrin"),
("stromspeicher kosten","commercial","MOFU","Stromspeicher","/stromspeicher","high","high",3,"Katrin"),
("batteriespeicher photovoltaik","commercial","MOFU","Stromspeicher","/stromspeicher","high","high",3,"All"),
("stromspeicher nachrüsten","commercial","BOFU","Stromspeicher","/speicher-nachruesten","medium","medium",3,"Sabine"),
("speicher nachrüsten alte pv anlage","commercial","BOFU","Stromspeicher","/speicher-nachruesten","low","low",3,"Sabine"),
("stromspeicher größe berechnen","informational","MOFU","Stromspeicher","/ratgeber/stromspeicher-lohnt-sich","medium","medium",3,"Katrin"),
("lfp speicher sicherheit","informational","MOFU","Stromspeicher","/stromspeicher","low","low",2,"Sabine"),
("stromspeicher notstrom","informational","MOFU","Stromspeicher","/ratgeber/stromspeicher-lohnt-sich","medium","medium",2,"Thomas"),
("ac gekoppelter speicher nachrüsten","informational","MOFU","Stromspeicher","/speicher-nachruesten","low","low",3,"Sabine"),
("eeg vergütung ausgelaufen was tun","informational","MOFU","Stromspeicher","/speicher-nachruesten","low","low",3,"Sabine"),
("ausgeförderte pv anlage speicher","commercial","BOFU","Stromspeicher","/speicher-nachruesten","low","low",3,"Sabine"),
("stromspeicher förderung 2026","informational","MOFU","Stromspeicher","/ratgeber/stromspeicher-lohnt-sich","medium","high",2,"All"),
# Cluster: Unabhängigkeit / EMS
("autarkie eigenheim photovoltaik","informational","TOFU","Unabhängigkeit","/ratgeber/energieunabhaengigkeit-eigenheim","medium","medium",3,"Thomas"),
("autarkiegrad berechnen","informational","MOFU","Unabhängigkeit","/ratgeber/energieunabhaengigkeit-eigenheim","low","medium",3,"Thomas"),
("energiemanagement photovoltaik","commercial","MOFU","Unabhängigkeit","/energiemanagement","medium","medium",3,"Thomas"),
("pv überschussladen wallbox","informational","MOFU","Unabhängigkeit","/energiemanagement","medium","medium",3,"Thomas"),
("photovoltaik wärmepumpe kombinieren","informational","MOFU","Unabhängigkeit","/unabhaengigkeit","medium","high",3,"Thomas"),
("pv anlage e-auto laden","informational","MOFU","Unabhängigkeit","/unabhaengigkeit","medium","medium",3,"Thomas"),
("sg ready wärmepumpe photovoltaik","informational","MOFU","Unabhängigkeit","/energiemanagement","low","low",2,"Thomas"),
("dynamischer stromtarif mit pv und speicher","informational","MOFU","Unabhängigkeit","/energiemanagement","low","medium",2,"Thomas"),
("unabhängig vom strompreis","informational","TOFU","Unabhängigkeit","/ratgeber/energieunabhaengigkeit-eigenheim","low","low",2,"Thomas"),
# Cluster: Installation
("photovoltaik installation ablauf","informational","MOFU","Installation","/ratgeber/photovoltaik-installation-ablauf","medium","medium",3,"Katrin"),
("dach für photovoltaik geeignet","informational","TOFU","Installation","/ratgeber/photovoltaik-installation-ablauf","medium","medium",3,"Katrin"),
("pv anlage anmelden marktstammdatenregister","informational","MOFU","Installation","/ratgeber/photovoltaik-installation-ablauf","medium","medium",1,"All"),
("zählerschrank photovoltaik kosten","informational","MOFU","Installation","/ratgeber/photovoltaik-installation-ablauf","low","low",2,"Katrin"),
("solarpflicht dachsanierung","informational","TOFU","Installation","/ratgeber/photovoltaik-installation-ablauf","medium","medium",2,"All"),
("solarpflicht hamburg","informational","TOFU","Installation","/ratgeber/photovoltaik-installation-ablauf","low","medium",2,"All"),
("ost west dach photovoltaik","informational","MOFU","Installation","/solaranlagen","medium","medium",2,"Katrin"),
("photovoltaik angebot vergleichen checkliste","commercial","BOFU","Installation","/ratgeber/photovoltaik-installation-ablauf","low","low",3,"Katrin"),
# Cluster: Energiesparen (TOFU)
("stromkosten senken haushalt","informational","TOFU","Energiesparen","/ratgeber/stromkosten-senken-haushalt","high","high",1,"All"),
("strompreis 2026","informational","TOFU","Energiesparen","/ratgeber/stromkosten-senken-haushalt","high","high",1,"All"),
("stromverbrauch 4 personen haushalt","informational","TOFU","Energiesparen","/ratgeber/stromkosten-senken-haushalt","high","high",1,"Katrin"),
("dynamischer stromtarif lohnt sich","informational","TOFU","Energiesparen","/ratgeber/stromkosten-senken-haushalt","medium","high",1,"Thomas"),
("strom sparen einfamilienhaus","informational","TOFU","Energiesparen","/ratgeber/stromkosten-senken-haushalt","medium","high",1,"All"),
# Local / transactional
("solaranlage berlin","transactional","BOFU","Lokal","/beratung","medium","high",3,"Sabine"),
("photovoltaik brandenburg","transactional","BOFU","Lokal","/fuer-familien","medium","high",3,"Katrin"),
("photovoltaik potsdam","transactional","BOFU","Lokal","/fuer-familien","low","medium",3,"Katrin"),
("solaranlage hamburg","transactional","BOFU","Lokal","/beratung","medium","high",3,"Thomas"),
("photovoltaik münchen","transactional","BOFU","Lokal","/unabhaengigkeit","medium","high",3,"Thomas"),
("stromspeicher berlin","transactional","BOFU","Lokal","/speicher-nachruesten","low","medium",3,"Sabine"),
("solarteur berlin spandau","transactional","BOFU","Lokal","/beratung","low","low",3,"Sabine"),
("photovoltaik falkensee","transactional","BOFU","Lokal","/fuer-familien","low","low",3,"Katrin"),
("pv anlage landkreis münchen","transactional","BOFU","Lokal","/unabhaengigkeit","low","medium",3,"Thomas"),
("photovoltaik beratung kostenlos","transactional","BOFU","Lokal","/beratung","medium","high",3,"All"),
# Balcony (adjacent, renters - low business fit)
("balkonkraftwerk mit speicher","commercial","MOFU","Angrenzend","/ratgeber","high","high",1,"Renter"),
("balkonkraftwerk oder pv anlage","informational","TOFU","Angrenzend","/ratgeber/solaranlage-kosten-wirtschaftlichkeit-2026","medium","medium",2,"Katrin"),
]

SCORE = {"high": 3, "medium": 2, "low": 1}
INTENT_VAL = {"transactional": 3, "commercial": 3, "informational": 2}

rows = []
for i, (kw, intent, funnel, cluster, lp, dem, comp, fit, persona) in enumerate(K, 1):
    # Priority = business fit × intent value × demand ÷ competition  (normalised to 0–100)
    raw = fit * INTENT_VAL[intent] * SCORE[dem] / SCORE[comp]
    rows.append(dict(id=f"KW{i:03d}", keyword=kw, search_intent=intent, funnel_stage=funnel, topic_cluster=cluster,
                     recommended_landing_page=lp, persona=persona, relative_demand_est=dem, competition_est=comp,
                     business_fit_1to3=fit, priority_raw=round(raw, 2)))
mx = max(r["priority_raw"] for r in rows)
for r in rows:
    r["priority_score_0to100"] = round(100 * r["priority_raw"] / mx)
    r["priority_tier"] = "P1" if r["priority_score_0to100"] >= 60 else "P2" if r["priority_score_0to100"] >= 30 else "P3"
    r["volume_source"] = "NOT MEASURED - validate in Google Keyword Planner / Search Console"
rows.sort(key=lambda r: -r["priority_score_0to100"])
out = Path(__file__).parent / "keyword-research.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print(f"{len(rows)} keywords -> {out}")
from collections import Counter
print(Counter(r['topic_cluster'] for r in rows)); print(Counter(r['priority_tier'] for r in rows))
