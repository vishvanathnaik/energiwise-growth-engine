"""
EnergiWise acquisition economics model — 12 months (Jan–Dec 2027), three scenarios, sensitivity, budget levels.

  python3 financial-model/financial_model.py

Single source of truth: the ASSUMPTIONS table below. The script writes
  financial-model/assumptions.csv                       (register: values, rationale, what must be validated)
  financial-model/output/scenario_monthly.csv           (month-by-month, all scenarios)
  financial-model/output/scenario_summary.csv
  financial-model/output/sensitivity_tornado.csv        (one driver at a time, conservative ↔ optimistic)
  financial-model/output/cac_grid_close_x_cpl.csv       (two-way: close rate × CPL → cohort CAC)
  financial-model/output/budget_levels.csv              (€20k–50k/month with rising CPL; marginal CAC)
  financial-model/output/tornado.html                   (chart; rendered to PNG by scripts/render_creatives.cjs-style step)
  financial-model/EnergiWise_financial_model.xlsx       (live Excel formulas, scenario switch on the Model sheet)

Everything is an ASSUMPTION for a fictional company. It is a marketing-contribution model, not a company P&L
(no fixed overhead, financing, tax, warranty provisions or working capital).
"""
from __future__ import annotations

import csv
import html
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FM = ROOT / "financial-model"
OUT = FM / "output"
SCEN = ["conservative", "base", "optimistic"]
MONTHS = ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"]
SEASON = [0.85, 0.90, 1.05, 1.15, 1.15, 1.10, 1.00, 0.90, 1.00, 1.00, 0.95, 0.85]  # demand index [ASSUMPTION: spring peak]

# id, key, name, unit, conservative, base, optimistic, rationale/source, validate how
ASSUMPTIONS = [
    ("A-03", "budget", "Total monthly marketing budget", "€/month", 30000, 30000, 30000,
     "Decision, not a forecast (strategy/acquisition-strategy.md §3). Varied separately in budget_levels.csv", "Board/finance approval"),
    ("A-04", "paid_share", "Share of budget spent as paid media", "%", 0.70, 0.70, 0.70,
     "Search 40 % + Meta 25 % + YouTube/LinkedIn 5 %; rest = SEO writers, CRM tooling, referral rewards, testing", "Monthly spend reconciliation"),
    ("A-05", "cpl", "Blended paid cost per lead", "€", 110, 85, 70,
     "Plan targets: Search ≤ €90, Meta ≤ €70. Synthetic Q1: €75 / €84 (simulated). No real benchmark available", "First 6–8 weeks of live campaigns at ≥ 100 leads"),
    ("A-06", "np_start", "Non-paid leads in month 1 (organic, direct, e-mail, referral)", "leads/month", 60, 80, 100,
     "Synthetic Q1 average ≈ 83/month (simulated)", "GA4 + CRM source field, month 1–3"),
    ("A-06b", "np_growth", "Monthly growth of non-paid leads", "%/month", 0.03, 0.06, 0.08,
     "SEO compounding as articles index; no source — pure assumption", "Search Console clicks trend after 3 months"),
    ("A-06c", "np_cap", "Ceiling for non-paid leads", "leads/month", 120, 160, 220,
     "Prevents unbounded compounding", "Re-estimate after 6 months"),
    ("A-07", "booked", "Lead → consultation booked", "%", 0.25, 0.31, 0.35,
     "Plan ≥ 30 %; synthetic 31.7 % (simulated)", "CRM, first 300 leads"),
    ("A-09", "show", "Consultation show rate (held ÷ booked)", "%", 0.80, 0.85, 0.90,
     "Synthetic 85.6 % (simulated); reminders T2 in automation", "Calendar data, first 100 bookings"),
    ("A-08", "close", "Close rate (contracts ÷ consultations held)", "%", 0.14, 0.20, 0.25,
     "Plan 25 %; synthetic 14.6 % (simulated). The most uncertain and most influential input", "Sales CRM, first 100 held consultations — highest priority"),
    ("A-13", "cancel", "Cancellations after signing (withdrawal, financing, roof issues)", "%", 0.10, 0.06, 0.04,
     "14-day withdrawal right for distance contracts + technical survey failures; no source — assumption", "Ops data after first 50 contracts"),
    ("A-10", "aov", "Average contract value (segment mix)", "€", 15500, 17400, 19000,
     "Mix 55 % new PV family €17.5k, 20 % independence €29k, 25 % retrofit €7.8k ≈ €17.4k; price ranges from S12", "Signed contracts by segment"),
    ("A-12", "gm", "Gross margin on contract value", "%", 0.22, 0.27, 0.32,
     "No public source for installer margins found — assumption to be replaced by real COGS", "Finance: hardware + installation + permits per job"),
    ("A-11", "sales_lag", "Lag lead → contract signed", "months", 2, 1, 1,
     "High-ticket decision; consultation + written offer + comparison", "Days-to-contract in CRM"),
    ("A-15", "install_lag", "Lag contract → installation (revenue recognised)", "months", 3, 2, 2,
     "Survey, grid registration, hardware lead time", "Ops planning data"),
    ("A-14", "capacity", "Installation capacity", "installs/month", 20, 25, 30,
     "2 own crews + subcontractor [ASSUMPTION]", "Operations"),
    ("A-16", "cpl_elasticity", "CPL elasticity to paid budget", "exponent", 0.40, 0.30, 0.20,
     "CPL × (budget ratio)^e — diminishing returns as cheap auctions are exhausted; assumption", "Budget step tests (±20 %) per campaign"),
]
REF = [("A-01", "Q1 goal (reference, not an input)", "240 qualified consultations, 60 signed contracts in Q1"),
       ("A-02", "CAC target (reference)", "≤ €1,600 blended")]


SHORT = {"A-08": "Close rate", "A-12": "Gross margin", "A-07": "Lead → consultation booked", "A-05": "Paid cost per lead",
         "A-10": "Average contract value", "A-06": "Non-paid leads, month 1", "A-09": "Show rate", "A-06b": "Non-paid lead growth",
         "A-13": "Cancellations", "A-06c": "Non-paid lead ceiling"}


def params(s: str) -> dict:
    i = SCEN.index(s)
    return {a[1]: a[4 + i] for a in ASSUMPTIONS}


# ----------------------------------------------------------------------------- model
def run(p: dict) -> dict:
    m = list(range(1, 13))
    spend = [p["budget"]] * 12
    paid = [p["budget"] * p["paid_share"]] * 12
    paid_leads = [paid[t] / p["cpl"] * SEASON[t] for t in range(12)]
    np_leads = [min(p["np_cap"], p["np_start"] * (1 + p["np_growth"]) ** t) * SEASON[t] for t in range(12)]
    leads = [a + b for a, b in zip(paid_leads, np_leads)]
    booked = [x * p["booked"] for x in leads]
    held = [x * p["show"] for x in booked]
    sl, il = int(p["sales_lag"]), int(p["install_lag"])
    signed = [(held[t - sl] if t - sl >= 0 else 0) * p["close"] for t in range(12)]
    net = [x * (1 - p["cancel"]) for x in signed]
    installable = [net[t - il] if t - il >= 0 else 0 for t in range(12)]
    installs, backlog, b = [], [], 0.0
    for t in range(12):
        n = min(p["capacity"], b + installable[t])
        b = b + installable[t] - n
        installs.append(n)
        backlog.append(b)
    revenue = [x * p["aov"] for x in installs]
    gp = [x * p["gm"] for x in revenue]
    contrib = [g - s for g, s in zip(gp, spend)]
    cum, c = [], 0.0
    for x in contrib:
        c += x
        cum.append(c)
    cohort_contracts = sum(leads) * p["booked"] * p["show"] * p["close"] * (1 - p["cancel"])
    gp_per_contract = p["aov"] * p["gm"]
    return dict(month=m, season=SEASON, spend=spend, paid_media=paid, paid_leads=paid_leads, nonpaid_leads=np_leads, leads=leads,
                booked=booked, held=held, signed=signed, net_contracts=net, installable=installable, installs=installs, backlog=backlog,
                revenue=revenue, gross_profit=gp, contribution=contrib, cum_contribution=cum,
                summary=dict(spend=sum(spend), leads=sum(leads), consultations_held=sum(held), net_contracts_in_year=sum(net),
                             installs=sum(installs), revenue_recognised=sum(revenue), gross_profit=sum(gp), contribution_recognised=sum(contrib),
                             backlog_end=backlog[-1], contracted_value_in_year=sum(net) * p["aov"],
                             cac_calendar=sum(spend) / sum(net) if sum(net) else math.inf,
                             cohort_contracts=cohort_contracts, cac_cohort=sum(spend) / cohort_contracts,
                             gp_per_contract=gp_per_contract, gp_to_cac=gp_per_contract / (sum(spend) / cohort_contracts),
                             cohort_contribution=cohort_contracts * gp_per_contract - sum(spend)))


def with_budget(p: dict, budget: float, base_budget=30000) -> dict:
    q = dict(p)
    q["budget"] = budget
    q["cpl"] = p["cpl"] * (budget / base_budget) ** p["cpl_elasticity"]
    return q


# ----------------------------------------------------------------------------- outputs
def wcsv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def r(x, d=1):
    return round(x, d) if isinstance(x, float) and math.isfinite(x) else x


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    wcsv(FM / "assumptions.csv",
         [dict(id=a[0], key=a[1], assumption=a[2], unit=a[3], conservative=a[4], base=a[5], optimistic=a[6], rationale_source=a[7], validate_with=a[8], label="ASSUMPTION") for a in ASSUMPTIONS]
         + [dict(id=i, key="", assumption=n, unit="", conservative="", base=v, optimistic="", rationale_source="strategy/acquisition-strategy.md", validate_with="", label="TARGET") for i, n, v in REF])
    res = {s: run(params(s)) for s in SCEN}
    monthly = []
    for s in SCEN:
        for t in range(12):
            monthly.append({"scenario": s, "month": f"2027-{t+1:02d}", **{k: r(v[t], 2) for k, v in res[s].items() if k not in {"summary", "month"}}})
    wcsv(OUT / "scenario_monthly.csv", monthly)
    wcsv(OUT / "scenario_summary.csv", [{"scenario": s, **{k: r(v, 1) for k, v in res[s]["summary"].items()}} for s in SCEN])

    # Tornado: each driver from conservative to optimistic, others at base
    base = params("base")
    b_sum = run(base)["summary"]
    tor = []
    for a in ASSUMPTIONS:
        k = a[1]
        if a[4] == a[6] or k in {"cpl_elasticity"}:
            continue
        lo, hi = run({**base, k: a[4]})["summary"], run({**base, k: a[6]})["summary"]
        tor.append(dict(id=a[0], driver=a[2], conservative_value=a[4], optimistic_value=a[6],
                        cohort_contribution_low=round(lo["cohort_contribution"]), cohort_contribution_high=round(hi["cohort_contribution"]),
                        swing=round(abs(hi["cohort_contribution"] - lo["cohort_contribution"])),
                        cac_cohort_low_case=round(lo["cac_cohort"]), cac_cohort_high_case=round(hi["cac_cohort"])))
    tor.sort(key=lambda x: -x["swing"])
    wcsv(OUT / "sensitivity_tornado.csv", tor)

    grid = []
    for close in [0.12, 0.14, 0.16, 0.18, 0.20, 0.22, 0.25, 0.28]:
        row = {"close_rate": close}
        for cpl in [60, 70, 85, 100, 110, 130]:
            row[f"cpl_{cpl}"] = round(run({**base, "close": close, "cpl": cpl})["summary"]["cac_cohort"])
        grid.append(row)
    wcsv(OUT / "cac_grid_close_x_cpl.csv", grid)

    levels, prev = [], None
    for s in SCEN:
        for bud in [20000, 25000, 30000, 35000, 40000, 50000]:
            sm = run(with_budget(params(s), bud))["summary"]
            row = dict(scenario=s, budget_month=bud, effective_cpl=round(params(s)["cpl"] * (bud / 30000) ** params(s)["cpl_elasticity"], 1),
                       cohort_contracts_year=round(sm["cohort_contracts"], 1), cac_cohort=round(sm["cac_cohort"]),
                       cohort_contribution=round(sm["cohort_contribution"]), marginal_cac="")
            if prev and prev["scenario"] == s:
                dc = sm["cohort_contracts"] - prev["_c"]
                row["marginal_cac"] = round((bud - prev["budget_month"]) * 12 / dc) if dc > 0 else "inf"
            row["_c"] = sm["cohort_contracts"]
            levels.append(row)
            prev = row
    for x in levels:
        x.pop("_c")
    wcsv(OUT / "budget_levels.csv", levels)

    # break-evens (base funnel)
    be = {}
    gpc = base["aov"] * base["gm"]
    funnel = base["booked"] * base["show"] * (1 - base["cancel"])
    # cohort CAC = budget*12 / (leads*funnel*close); solve close for CAC == target or == GP per contract
    leads_year = run(base)["summary"]["leads"]
    be["close_rate_for_cac_1600"] = 30000 * 12 / (leads_year * funnel * 1600)
    be["close_rate_for_breakeven"] = 30000 * 12 / (leads_year * funnel * gpc)
    be["gp_per_contract_base"] = gpc
    return res, tor, grid, levels, be


# ----------------------------------------------------------------------------- tornado chart (HTML/SVG)
def tornado_html(tor, base_val):
    tor = [x for x in tor if x["swing"] > 0]
    W, H, left, right, rowh, top = 960, 40 + 44 * len(tor), 300, 30, 44, 10
    vals = [x["cohort_contribution_low"] for x in tor] + [x["cohort_contribution_high"] for x in tor] + [base_val]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.16
    lo, hi = lo - pad, hi + pad
    sx = lambda v: left + (v - lo) / (hi - lo) * (W - left - right)  # noqa: E731
    k = lambda v: f"€{v/1000:,.0f}k".replace(",", ".")  # noqa: E731
    bars = []
    for i, x in enumerate(tor):
        y = top + i * rowh
        a, b = x["cohort_contribution_low"], x["cohort_contribution_high"]
        for v, cls in [(a, "down"), (b, "up")]:
            x0, x1 = sorted([sx(base_val), sx(v)])
            bars.append(f'<rect class="{cls}" x="{x0:.1f}" y="{y+8}" width="{max(1,x1-x0-1):.1f}" height="22" rx="4"><title>{html.escape(x["driver"])}: {k(v)} ({"conservative" if cls=="down" else "optimistic"} value)</title></rect>')
        bars.append(f'<text class="lbl" x="{left-12}" y="{y+24}" text-anchor="end">{html.escape(x["id"])} · {html.escape(SHORT.get(x["id"], x["driver"]))}</text>')
        bars.append(f'<text class="val" x="{sx(min(a,b))-6:.1f}" y="{y+24}" text-anchor="end">{k(min(a,b))}</text>')
        bars.append(f'<text class="val" x="{sx(max(a,b))+6:.1f}" y="{y+24}">{k(max(a,b))}</text>')
    zero = f'<line class="zero" x1="{sx(0):.1f}" x2="{sx(0):.1f}" y1="{top-6}" y2="{H-20}"/><text class="axis" x="{sx(0):.1f}" y="{H-6}" text-anchor="middle">€0</text>' if lo < 0 < hi else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Sensitivity — cohort contribution</title>
<style>
:root{{--bg:#ffffff;--ink:#1B2430;--muted:#556270;--grid:#d9dee3;--down:#f47230;--up:#257de0}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f1720;--ink:#e8edf2;--muted:#9aa7b4;--grid:#33404d;--down:#e76624;--up:#338ced}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:14px system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
.wrap{{width:{W}px;padding:20px 24px}} h1{{font-size:18px;margin:0 0 4px}} p{{margin:0 0 6px;color:var(--muted)}}
.down{{fill:var(--down)}} .up{{fill:var(--up)}} .lbl,.val,.axis{{fill:var(--ink);font-size:12.5px}} .val,.axis{{fill:var(--muted)}}
.base{{stroke:var(--ink);stroke-width:2}} .zero{{stroke:var(--grid);stroke-dasharray:4 4}}
.legend span{{display:inline-flex;align-items:center;gap:6px;margin-right:16px;color:var(--muted)}} .sw{{width:12px;height:12px;border-radius:3px;display:inline-block}}
</style></head><body><div class="wrap">
<h1>What moves 12-month cohort contribution most? (base case {k(base_val)})</h1>
<p>One driver at a time moved to its conservative or optimistic value; all others at base. ASSUMPTIONS for a fictional company — not a forecast.</p>
<p>Not shown: sales lag, installation lag and capacity — they shift <em>when</em> revenue is recognised, not how much the year's leads eventually earn (see calendar metrics).</p>
<div class="legend"><span><i class="sw" style="background:var(--down)"></i>Conservative value</span><span><i class="sw" style="background:var(--up)"></i>Optimistic value</span><span>Vertical line = base case</span></div>
<svg width="{W}" height="{H}" role="img" aria-label="Tornado chart of contribution sensitivity">
{zero}
{''.join(bars)}
<line class="base" x1="{sx(base_val):.1f}" x2="{sx(base_val):.1f}" y1="{top-6}" y2="{H-24}"/>
</svg>
<table style="position:absolute;left:-9999px" aria-label="Data table"><tr><th>Driver</th><th>Conservative</th><th>Optimistic</th></tr>
{''.join(f'<tr><td>{html.escape(x["driver"])}</td><td>{x["cohort_contribution_low"]}</td><td>{x["cohort_contribution_high"]}</td></tr>' for x in tor)}</table>
</div></body></html>"""


# ----------------------------------------------------------------------------- Excel with live formulas
def build_excel(res):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.workbook.defined_name import DefinedName
    from openpyxl.worksheet.datavalidation import DataValidation

    wb = Workbook()
    navy, sky = PatternFill("solid", fgColor="0B2A3C"), PatternFill("solid", fgColor="E6F0F4")
    inp = PatternFill("solid", fgColor="FFF4D6")
    white = Font(color="FFFFFF", bold=True)
    bold = Font(bold=True)

    ws = wb.active
    ws.title = "README"
    lines = ["EnergiWise GmbH (FICTIONAL) — acquisition economics model, Jan–Dec 2027",
             "All inputs are ASSUMPTIONS. Not a forecast, not a company P&L (no overhead, tax, financing, warranty).",
             "How to use: pick a scenario in Model!C2. Edit yellow cells on 'Assumptions' to test your own values.",
             "Formulas mirror financial-model/financial_model.py; QA recalculates this file in LibreOffice and compares to Python.",
             "Cohort CAC = spend ÷ contracts that this year's leads eventually produce (avoids the lag cut-off at year end).",
             "Calendar CAC = spend ÷ contracts signed inside the calendar year (penalised by sales lag in a launch year)."]
    for i, t in enumerate(lines, 1):
        ws.cell(i, 1, t).font = bold if i == 1 else Font()
    ws.column_dimensions["A"].width = 120

    a = wb.create_sheet("Assumptions")
    hdr = ["ID", "Key", "Assumption", "Unit", "Conservative", "Base", "Optimistic", "Selected", "Rationale / source", "Validate with"]
    for j, h in enumerate(hdr, 1):
        c = a.cell(1, j, h)
        c.fill, c.font = navy, white
    for i, row in enumerate(ASSUMPTIONS, 2):
        for j, v in enumerate([row[0], row[1], row[2], row[3], row[4], row[5], row[6]], 1):
            c = a.cell(i, j, v)
            if j in (5, 6, 7):
                c.fill = inp
                if row[3] == "%" or row[3] == "%/month":
                    c.number_format = "0.0%"
                elif row[3] == "€" or row[3] == "€/month":
                    c.number_format = "#,##0"
        a.cell(i, 8, f"=INDEX(E{i}:G{i},1,Model!$C$3)").font = bold
        a.cell(i, 8).number_format = a.cell(i, 6).number_format
        a.cell(i, 9, row[7])
        a.cell(i, 10, row[8])
        wb.defined_names[row[1]] = DefinedName(row[1], attr_text=f"Assumptions!$H${i}")
    for col, w in zip("ABCDEFGHIJ", [7, 14, 52, 13, 13, 11, 12, 11, 80, 48]):
        a.column_dimensions[col].width = w
    a.freeze_panes = "C2"

    m = wb.create_sheet("Model")
    m["A1"] = "Scenario model (live formulas)"
    m["A1"].font = Font(bold=True, size=13)
    m["B2"] = "Scenario →"
    m["C2"] = "base"
    m["C2"].fill = inp
    dv = DataValidation(type="list", formula1='"conservative,base,optimistic"', allow_blank=False)
    m.add_data_validation(dv)
    dv.add("C2")
    m["B3"] = "Scenario index"
    m["C3"] = '=MATCH(C2,{"conservative","base","optimistic"},0)'
    cols = [chr(ord("C") + t) for t in range(12)]  # C..N
    rows = [("Month #", None), ("Month", None), ("Demand index", None), ("Marketing spend €", "budget"),
            ("Paid media €", "{c}8*0+budget*paid_share"), ("Paid leads", "{c}9/cpl*{c}7"),
            ("Non-paid leads", "MIN(np_cap,np_start*(1+np_growth)^({c}5-1))*{c}7"), ("Total leads", "{c}10+{c}11"),
            ("Consultations booked", "{c}12*booked"), ("Consultations held", "{c}13*show"),
            ("Contracts signed (gross)", "IF({c}5-sales_lag<1,0,INDEX($C$14:$N$14,1,{c}5-sales_lag))*close"),
            ("Net contracts", "{c}15*(1-cancel)"), ("Installable this month", "IF({c}5-install_lag<1,0,INDEX($C$16:$N$16,1,{c}5-install_lag))"),
            ("Installations", "MIN(capacity,{p}19+{c}17)"), ("Backlog end of month", "{p}19+{c}17-{c}18"),
            ("Revenue recognised €", "{c}18*aov"), ("Gross profit €", "{c}20*gm"), ("Contribution after marketing €", "{c}21-{c}8"),
            ("Cumulative contribution €", "{p}23+{c}22")]
    # rows start at 5
    for i, (label, f) in enumerate(rows, 5):
        m.cell(i, 2, label).font = bold if label in {"Total leads", "Net contracts", "Contribution after marketing €"} else Font()
        for t, col in enumerate(cols):
            prev = chr(ord(col) - 1)
            if i == 5:
                v = t + 1
            elif i == 6:
                v = f"2027-{MONTHS[t]}"
            elif i == 7:
                v = SEASON[t]
            elif i == 8:
                v = "=budget"
            else:
                expr = f.format(c=col, p=prev)
                if t == 0:
                    expr = expr.replace(f"{prev}19+", "0+").replace(f"{prev}23+", "0+")
                if i == 9:
                    expr = "budget*paid_share"
                v = "=" + expr
            c = m.cell(i, 3 + t, v)
            c.number_format = "#,##0" if i >= 8 else ("0.00" if i == 7 else "General")
        if i >= 8 and i not in (19, 23):
            m.cell(i, 15, f"=SUM(C{i}:N{i})").font = bold
            m.cell(i, 15).number_format = "#,##0"
    m.cell(4, 15, "Year").font = bold
    for j in range(2, 16):
        m.cell(4, j).fill = sky
    k0 = 26
    kpis = [("Net contracts signed in year", "=O16", "#,##0.0"), ("Calendar CAC €", "=O8/O16", "#,##0"),
            ("Cohort contracts (this year's leads)", "=O12*booked*show*close*(1-cancel)", "#,##0.0"),
            ("Cohort CAC €", f"=O8/C{k0+2}", "#,##0"), ("Gross profit per contract €", "=aov*gm", "#,##0"),
            ("GP per contract ÷ cohort CAC", f"=C{k0+4}/C{k0+3}", "0.00"),
            ("Cohort contribution €", f"=C{k0+2}*C{k0+4}-O8", "#,##0"), ("Revenue recognised in year €", "=O20", "#,##0"),
            ("Backlog at year end (installs)", "=N19", "#,##0.0")]
    m.cell(k0 - 1, 2, "KPIs").font = Font(bold=True, size=12)
    for i, (lab, f, nf) in enumerate(kpis, k0):
        m.cell(i, 2, lab)
        c = m.cell(i, 3, f)
        c.number_format, c.font = nf, bold
    m.column_dimensions["B"].width = 36
    for col in cols + ["O"]:
        m.column_dimensions[col].width = 11
    m.freeze_panes = "C5"

    s = wb.create_sheet("Scenario results (static)")
    s.append(["Values computed by financial_model.py for all three scenarios (static copy for comparison)"])
    keys = list(res["base"]["summary"].keys())
    s.append(["metric"] + SCEN)
    for k in keys:
        s.append([k] + [round(res[x]["summary"][k], 1) for x in SCEN])
    s.column_dimensions["A"].width = 32
    path = FM / "EnergiWise_financial_model.xlsx"
    wb.save(path)
    return path, k0


def main():
    res, tor, grid, levels, be = build()
    base_val = res["base"]["summary"]["cohort_contribution"]
    (OUT / "tornado.html").write_text(tornado_html(tor, base_val), encoding="utf-8")
    path, _ = build_excel(res)
    print("Scenario summary (12 months, ASSUMPTIONS):")
    keys = ["leads", "consultations_held", "net_contracts_in_year", "cac_calendar", "cohort_contracts", "cac_cohort", "gp_per_contract",
            "gp_to_cac", "cohort_contribution", "revenue_recognised", "contribution_recognised", "backlog_end"]
    print(f"{'metric':28}" + "".join(f"{s:>15}" for s in SCEN))
    for k in keys:
        print(f"{k:28}" + "".join(f"{res[s]['summary'][k]:>15,.1f}" for s in SCEN))
    print("\nTop drivers (swing in cohort contribution):")
    for x in tor[:5]:
        print(f"  {x['id']:6} {x['driver'][:50]:50} €{x['cohort_contribution_low']:>10,} … €{x['cohort_contribution_high']:>10,}")
    print(f"\nBreak-even (base funnel): close rate for cohort CAC ≤ €1,600: {be['close_rate_for_cac_1600']:.1%}; "
          f"for zero cohort contribution: {be['close_rate_for_breakeven']:.1%}")
    print("Budget levels (base):", [(x["budget_month"], x["cac_cohort"], x["marginal_cac"]) for x in levels if x["scenario"] == "base"])
    print("Wrote", path.relative_to(ROOT))
    (OUT / "break_even.csv").write_text("metric,value\n" + "\n".join(f"{k},{v:.4f}" for k, v in be.items()) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
