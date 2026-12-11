"""Generate Google Ads Editor-style CSVs for the EnergiWise search account and validate them.

NOTHING IS UPLOADED OR LAUNCHED. Budgets are planning assumptions (A-03 in financial-model/assumptions.csv).
Validation enforced: RSA headline <= 30 chars, description <= 90 chars, path <= 15 chars, >= 15 headlines per RSA.
"""
import csv
import sys
from pathlib import Path

OUT = Path(__file__).parent / "google-ads"
OUT.mkdir(exist_ok=True)

LOCATIONS = {
    "BB-BER": "Berlin (outer districts: Spandau, Reinickendorf, Steglitz-Zehlendorf, Treptow-Köpenick, Marzahn-Hellersdorf) + Brandenburg Berlin-belt postcodes (radius 40 km)",
    "HH": "Hamburg + Pinneberg, Stormarn, Harburg districts",
    "MUC": "München + Landkreis München, Starnberg, Fürstenfeldbruck, Dachau, Ebersberg",
}

CAMPAIGNS = [
    # name, daily budget EUR, bidding, notes
    ("EW_Search_Brand_DE", 15, "Target impression share 90% (top of page)", "Protect brand; cheap clicks"),
    ("EW_Search_PV-Speicher_Generic_BB-BER", 160, "Maximize conversions -> switch to tCPA €90 after 30 conv.", "Core new-PV demand Berlin/Brandenburg"),
    ("EW_Search_PV-Speicher_Generic_HH-MUC", 120, "Maximize conversions -> tCPA after 30 conv.", "Core new-PV demand Hamburg/Munich"),
    ("EW_Search_Speicher-Nachruesten_All", 70, "Maximize conversions", "Retrofit (Sabine) — separate budget control"),
    ("EW_Search_EMS-Unabhaengigkeit_All", 35, "Maximize clicks (cap CPC €4) -> Max conv.", "Thomas persona; lower volume"),
]

AD_GROUPS = {
    "EW_Search_Brand_DE": {
        "Brand": (["energiwise", "energi wise", "energiwise solar"], "/"),
    },
    "EW_Search_PV-Speicher_Generic_BB-BER": {
        "Kosten": (["photovoltaik kosten einfamilienhaus", "solaranlage mit speicher kosten", "pv anlage kosten pro kwp", "solaranlage 8 kwp kosten"], "/preise"),
        "Rechner": (["photovoltaik rechner", "solaranlage amortisation berechnen", "photovoltaik eigenverbrauch berechnen"], "/preise#rechner"),
        "Lohnt-sich": (["lohnt sich photovoltaik", "lohnt sich solaranlage mit speicher"], "/fuer-familien"),
        "Lokal": (["solaranlage berlin", "photovoltaik brandenburg", "photovoltaik potsdam", "photovoltaik falkensee"], "/fuer-familien"),
    },
    "EW_Search_PV-Speicher_Generic_HH-MUC": {
        "Kosten": (["photovoltaik kosten einfamilienhaus", "solaranlage mit speicher kosten"], "/preise"),
        "Lokal": (["solaranlage hamburg", "photovoltaik münchen", "pv anlage landkreis münchen"], "/beratung"),
        "Waermepumpe-EAuto": (["photovoltaik wärmepumpe kombinieren", "pv anlage e-auto laden"], "/unabhaengigkeit"),
    },
    "EW_Search_Speicher-Nachruesten_All": {
        "Nachruesten": (["stromspeicher nachrüsten", "speicher nachrüsten pv anlage", "batteriespeicher nachrüsten"], "/speicher-nachruesten"),
        "EEG-Ende": (["eeg vergütung ausgelaufen", "ausgeförderte pv anlage speicher"], "/speicher-nachruesten"),
        "Speicher-Kosten": (["stromspeicher kosten", "batteriespeicher photovoltaik kosten"], "/stromspeicher"),
    },
    "EW_Search_EMS-Unabhaengigkeit_All": {
        "EMS": (["energiemanagement photovoltaik", "pv überschussladen wallbox", "sg ready wärmepumpe photovoltaik"], "/energiemanagement"),
    },
}

# Match-type policy: exact + phrase for every keyword; broad only in Generic Kosten ad groups once tCPA bidding has data.
MATCH_TYPES = ["Exact", "Phrase"]

NEGATIVES_SHARED = [
    # Renters / DIY / jobs / B2B / irrelevant
    "balkonkraftwerk", "mieter", "mietwohnung", "selber bauen", "selbst bauen", "diy", "gebraucht", "ebay", "kleinanzeigen",
    "job", "jobs", "stellenangebot", "ausbildung", "gehalt", "praktikum", "solarteur werden",
    "gewerbe", "freiflächenanlage", "solarpark", "agri pv", "industrie", "landwirtschaft",
    "camping", "wohnmobil", "boot", "garten", "inselanlage", "12v", "powerbank",
    "aktie", "aktien", "etf", "börse", "insolvenz", "pleite",
    "kostenlos herunterladen", "pdf", "wikipedia", "definition",
    "mieten statt kaufen",  # we don't offer lease (avoid lease-intent clicks)
]
NEGATIVE_LIST_COMPETITOR_HANDLING = "Do NOT bid on competitor brand terms at launch (trademark/brand-safety, poor CVR). Add competitor names as negatives in generic campaigns to keep query-level data clean: enpal, 1komma5, zolar, otovo, svea, eon solar."

RSA = {
    "headlines": [
        "Solaranlage mit Speicher", "Ersparnis selbst berechnen", "Alle Annahmen sichtbar",
        "Preise offen pro Posten", "Ohne Verkaufsdruck beraten", "Kostenlose Beratung buchen",
        "PV für Berlin & Brandenburg", "0 % MwSt. auf PV & Speicher", "Strom selbst nutzen",
        "Mit/ohne Speicher gerechnet", "Zertifizierte Fachbetriebe", "Angebot mit Einzelposten",
        "Kein Anruf ohne Terminwahl", "Speicher ehrlich bewertet", "Planbare Energiekosten",
        "Mehr eigenen Strom nutzen", "Video-Beratung in 30 Min.", "Rechner mit Quellen",
    ],
    "descriptions": [
        "Rechnen Sie Ertrag, Eigenverbrauch und Amortisation selbst – jede Annahme mit Quelle.",
        "Schriftliches Angebot mit Einzelposten: Gerüst, Zählerschrank, Anmeldung inklusive.",
        "Wir zeigen auch, wo sich ein Speicher langsamer rechnet. Sie entscheiden in Ruhe.",
        "Kostenlose 30-Minuten-Beratung per Video oder Telefon – zu Ihrem Wunschtermin.",
    ],
    "path1": "Solar", "path2": "Rechner",
}
RSA_RETROFIT = {
    "headlines": [
        "Speicher nachrüsten", "Für bestehende PV-Anlagen", "Gratis Kompatibilitäts-Check",
        "Mehr eigenen Strom behalten", "EEG-Vergütung läuft aus?", "Speicher ehrlich gerechnet",
        "Kein Anruf ohne Terminwahl", "Angebot klar und schriftlich", "Zertifizierte Fachbetriebe",
        "LFP-Speicher vom Fachbetrieb", "Beratung ohne Zeitdruck", "Berlin, Hamburg, München",
        "Wechselrichter-Check inklusive", "Eigenversorgung erhöhen", "Jetzt Check anfragen",
    ],
    "descriptions": [
        "Wir prüfen Wechselrichter, Zählerschrank und Platz – kostenlos und unverbindlich.",
        "Nach Ende der EEG-Vergütung wird selbst genutzter Strom besonders wertvoll.",
        "Ehrlich gerechnet: Was ein Speicher bringt und wie lange er zur Amortisation braucht.",
        "Rückruf nur zu Ihrem Wunschtermin. Angehörige können gern teilnehmen.",
    ],
    "path1": "Speicher", "path2": "Nachruesten",
}

def validate(rsa, name):
    errs = []
    if len(rsa["headlines"]) < 15: errs.append(f"{name}: needs >=15 headlines")
    if len(set(rsa["headlines"])) != len(rsa["headlines"]): errs.append(f"{name}: duplicate headlines")
    errs += [f"{name}: headline >30 ({len(h)}): {h}" for h in rsa["headlines"] if len(h) > 30]
    errs += [f"{name}: description >90 ({len(d)}): {d}" for d in rsa["descriptions"] if len(d) > 90]
    errs += [f"{name}: path >15: {p}" for p in (rsa["path1"], rsa["path2"]) if len(p) > 15]
    return errs

def main():
    errors = validate(RSA, "core") + validate(RSA_RETROFIT, "retrofit")
    if errors:
        print("\n".join(errors)); sys.exit(1)
    # campaigns.csv
    with (OUT / "campaigns.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Campaign", "Campaign Type", "Networks", "Budget (EUR/day)", "Monthly budget est. (x30.4)", "Bid Strategy", "Locations", "Location option", "Language", "Ad schedule", "Status", "Notes"])
        for name, b, bid, note in CAMPAIGNS:
            region = "BB-BER" if "BB-BER" in name else "HH" if "HH-MUC" in name else None
            loc = LOCATIONS[region] + ("; " + LOCATIONS["MUC"] if region == "HH" else "") if region else "; ".join(LOCATIONS.values())
            w.writerow([name, "Search", "Google Search only (no Search Partners, no Display)", b, round(b * 30.4), bid, loc, "Presence (people IN location), not interest", "German", "Mon–Sun 06:00–23:00", "Paused (not launched)", note])
    # keywords.csv
    n_kw = 0
    with (OUT / "keywords.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Campaign", "Ad Group", "Keyword", "Match Type", "Final URL", "Status"])
        for camp, groups in AD_GROUPS.items():
            for ag, (kws, url) in groups.items():
                for kw in kws:
                    for mt in MATCH_TYPES:
                        w.writerow([camp, ag, kw, mt, f"https://energiwise.example{url}", "Paused"]); n_kw += 1
    # negatives.csv
    with (OUT / "negative-keywords.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Shared negative list", "Keyword", "Match Type", "Applies to"])
        for kw in NEGATIVES_SHARED:
            w.writerow(["EW_Neg_Irrelevant", kw, "Phrase", "All non-brand campaigns"])
        for c in ["enpal", "1komma5", "zolar", "otovo", "svea", "eon solar"]:
            w.writerow(["EW_Neg_Competitors", c, "Phrase", "All non-brand campaigns"])
        # Cross-negatives to route traffic to the right campaign
        for kw in ["nachrüsten", "ausgefördert", "eeg vergütung ausgelaufen"]:
            w.writerow(["EW_Neg_RouteRetrofit", kw, "Phrase", "Generic PV campaigns"])
    # rsa.csv
    with (OUT / "responsive-search-ads.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        hdr = ["Campaign", "Ad Group", "Final URL", "Path 1", "Path 2"] + [f"Headline {i}" for i in range(1, 16)] + [f"Description {i}" for i in range(1, 5)]
        w.writerow(hdr)
        for camp, groups in AD_GROUPS.items():
            if camp == "EW_Search_Brand_DE":
                continue
            rsa = RSA_RETROFIT if "Speicher-Nachruesten" in camp else RSA
            for ag, (_, url) in groups.items():
                utm = f"?utm_source=google&utm_medium=cpc&utm_campaign={camp.lower()}&utm_content={ag.lower()}&utm_term={{keyword}}"
                w.writerow([camp, ag, f"https://energiwise.example{url}{utm}", rsa["path1"], rsa["path2"]] + rsa["headlines"][:15] + rsa["descriptions"])
    # copy bank with lengths
    with (OUT / "rsa-copy-bank.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Set", "Type", "Text", "Chars", "Limit", "Pin", "Message pillar"])
        pillar = lambda t: "Transparency" if any(x in t for x in ["Annahmen", "offen", "Einzelposten", "Quellen", "ehrlich", "selbst"]) else "Reliability" if any(x in t for x in ["Fachbetrieb", "Druck", "Anruf", "Zeitdruck", "schriftlich"]) else "Independence" if "eigen" in t.lower() else "Offer/Product"
        for setname, rsa in [("core", RSA), ("retrofit", RSA_RETROFIT)]:
            for i, h in enumerate(rsa["headlines"]):
                w.writerow([setname, "Headline", h, len(h), 30, "Pin pos.1" if i == 0 else "", pillar(h)])
            for d in rsa["descriptions"]:
                w.writerow([setname, "Description", d, len(d), 90, "", pillar(d)])
    total_daily = sum(c[1] for c in CAMPAIGNS)
    print(f"OK: {len(CAMPAIGNS)} campaigns, {sum(len(g) for g in AD_GROUPS.values())} ad groups, {n_kw} keyword rows, "
          f"{len(NEGATIVES_SHARED)+9} negatives, {len(RSA['headlines'])+len(RSA_RETROFIT['headlines'])} headlines. "
          f"Daily budget €{total_daily} ≈ €{round(total_daily*30.4):,}/month")

if __name__ == "__main__":
    main()
