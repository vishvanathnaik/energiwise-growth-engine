"""
AI-assisted workflow 3 — weekly performance report.

Reads the daily performance export (same columns as data/synthetic/SYNTHETIC_daily_marketing_performance.csv,
i.e. what a GA4 + ads + CRM export would provide), compares the chosen week with the previous week and the
trailing 4-week average, flags anomalies and data-quality issues, checks budget pacing and writes a report.
Optional --llm adds an executive summary drafted only from the report's own numbers.

  python3 automation/ai_workflows/weekly_report.py                      # latest complete week in the file
  python3 automation/ai_workflows/weekly_report.py --week 2027-03-15 --llm

Outputs: reports/weekly/weekly-report_<week>.md and .csv · Exit codes: 0 ok · 2 input/week error
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import llm  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data/synthetic/SYNTHETIC_daily_marketing_performance.csv"
REQUIRED = ["date", "week_start", "channel", "spend_eur", "impressions", "clicks", "sessions", "leads", "qualified_leads",
            "consultations_booked", "contracts", "revenue_eur", "data_label"]
SUM = ["spend_eur", "impressions", "clicks", "sessions", "leads", "qualified_leads", "consultations_booked", "contracts", "revenue_eur"]
PLAN_MONTHLY_MEDIA = {"paid_search": 12000, "paid_social": 7500}  # strategy/acquisition-strategy.md (A-03)
ANOMALY_REL = 0.25      # ±25 % vs trailing 4-week mean
MIN_VOLUME = 10         # ignore ratio swings on tiny bases


def div(a, b):
    return a / b if b else None


def kpis(t: dict) -> dict:
    return {"CTR": div(t["clicks"], t["impressions"]), "CPC": div(t["spend_eur"], t["clicks"]),
            "Session→lead CVR": div(t["leads"], t["sessions"]), "CPL": div(t["spend_eur"], t["leads"]),
            "Cost per qualified lead": div(t["spend_eur"], t["qualified_leads"]),
            "Lead→consult": div(t["consultations_booked"], t["leads"]), "Cost per consult": div(t["spend_eur"], t["consultations_booked"])}


def load(path: Path):
    if not path.exists():
        print(f"Input not found: {path}", file=sys.stderr)
        sys.exit(2)
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    miss = [c for c in REQUIRED if not rows or c not in rows[0]]
    if miss:
        print(f"Missing columns: {miss}", file=sys.stderr)
        sys.exit(2)
    bad = 0
    for r in rows:
        try:
            for c in SUM:
                r[c] = float(r[c] or 0)
        except ValueError:
            bad += 1
            r["_bad"] = True
    return [r for r in rows if not r.get("_bad")], bad


def aggregate(rows):
    agg = defaultdict(lambda: defaultdict(float))
    for r in rows:
        for key in (r["channel"], "ALL"):
            for c in SUM:
                agg[(r["week_start"], key)][c] += r[c]
    return agg


def fmt(name, v):
    if v is None:
        return "–"
    if name in {"CTR", "Session→lead CVR", "Lead→consult"}:
        return f"{v:.2%}"
    if name in {"CPC"}:
        return f"€{v:,.2f}"
    return f"€{v:,.0f}"


def build(rows, week: str, bad_rows: int):
    weeks = sorted({r["week_start"] for r in rows})
    days_in_week = defaultdict(set)
    for r in rows:
        days_in_week[r["week_start"]].add(r["date"])
    if week not in weeks:
        raise KeyError(week)
    i = weeks.index(week)
    prev = weeks[i - 1] if i > 0 else None
    trail = weeks[max(0, i - 4):i]
    agg = aggregate(rows)
    channels = sorted({r["channel"] for r in rows}) + ["ALL"]
    label = ", ".join(sorted({r["data_label"] for r in rows}))
    out_rows, anomalies, quality = [], [], []

    for ch in channels:
        cur = agg[(week, ch)]
        pv = agg[(prev, ch)] if prev else None
        tr = {c: sum(agg[(w, ch)][c] for w in trail) / len(trail) for c in SUM} if trail else None
        row = {"week_start": week, "channel": ch, **{c: round(cur[c], 2) for c in SUM}}
        for k, v in kpis(cur).items():
            row[k] = round(v, 4) if v is not None else ""
        for c in ["spend_eur", "leads", "qualified_leads", "consultations_booked"]:
            row[f"{c}_wow"] = round(div(cur[c] - pv[c], pv[c]), 3) if pv and pv[c] else ""
        out_rows.append(row)
        if tr and ch != "ALL":
            for c in ["leads", "qualified_leads", "spend_eur"]:
                base = tr[c]
                if base >= MIN_VOLUME and abs(cur[c] - base) / base > ANOMALY_REL:
                    anomalies.append(f"**{ch}** {c.replace('_', ' ')}: {cur[c]:,.0f} vs 4-week avg {base:,.0f} ({(cur[c]-base)/base:+.0%})")
            k_now, k_tr = kpis(cur)["CPL"], kpis(tr)["CPL"]
            if k_now and k_tr and cur["leads"] >= MIN_VOLUME and abs(k_now - k_tr) / k_tr > ANOMALY_REL:
                anomalies.append(f"**{ch}** CPL: €{k_now:,.0f} vs 4-week avg €{k_tr:,.0f} ({(k_now-k_tr)/k_tr:+.0%})")

    for r in rows:
        if r["week_start"] != week:
            continue
        if r["channel"].startswith("paid") and r["spend_eur"] > 0 and r["clicks"] == 0:
            quality.append(f"{r['date']} {r['channel']} {r['campaign'] if 'campaign' in r else ''}: spend without clicks — check ad platform / import")
        if r["sessions"] > 0 and r["leads"] > r["sessions"]:
            quality.append(f"{r['date']} {r['channel']}: more leads than sessions — tracking duplication?")
    n_days = len(days_in_week[week])
    if n_days < 7:
        quality.append(f"Week has only {n_days} days of data — compare with care")
    if bad_rows:
        quality.append(f"{bad_rows} input rows had non-numeric values and were skipped")

    pacing = []
    for ch, monthly in PLAN_MONTHLY_MEDIA.items():
        plan_week = monthly * 12 / 52 * n_days / 7
        actual = agg[(week, ch)]["spend_eur"]
        dev = div(actual - plan_week, plan_week)
        flag = " ⚠" if dev is not None and abs(dev) > 0.15 else ""
        pacing.append(f"| {ch} | €{plan_week:,.0f} | €{actual:,.0f} | {dev:+.0%}{flag} |")

    a = agg[(week, "ALL")]
    paid = {c: sum(agg[(week, ch)][c] for ch in channels if ch.startswith("paid")) for c in SUM}
    k = kpis(paid)  # paid spend over PAID leads only — never paid spend over all leads (incompatible denominator)
    end = (dt.date.fromisoformat(week) + dt.timedelta(days=6)).isoformat()
    L = [f"# Weekly performance report — week of {week} (to {end})", "",
         f"> **Data label: {label}.** " + ("These numbers are simulated for a portfolio project; they are not real campaign results." if "SYNTHETIC" in label else ""), "",
         "## Headline", "",
         f"- Spend €{a['spend_eur']:,.0f} · leads {a['leads']:,.0f} · qualified {a['qualified_leads']:,.0f} · consultations booked {a['consultations_booked']:,.0f} · contracts {a['contracts']:,.0f}",
         f"- Paid media: CPL {fmt('CPL', k['CPL'])} · cost per qualified lead {fmt('CPL', k['Cost per qualified lead'])} · cost per consultation {fmt('Cost per consult', k['Cost per consult'])} (paid spend ÷ paid-channel outcomes)",
         f"- Contracts this week: {a['contracts']:.0f} — weekly contract counts are too small to judge channel efficiency; use the quarterly CAC view." if a["contracts"] < 10 else "", "",
         "## By channel", "",
         "| Channel | Spend | Leads | WoW | Qualified | Consults | CPL | Cost/qual. lead | Session→lead |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in out_rows:
        wow = f"{r['leads_wow']:+.0%}" if r["leads_wow"] != "" else "–"
        kk = kpis({c: r[c] for c in SUM})
        L.append(f"| {r['channel']} | €{r['spend_eur']:,.0f} | {r['leads']:,.0f} | {wow} | {r['qualified_leads']:,.0f} | {r['consultations_booked']:,.0f} | "
                 f"{fmt('CPL', kk['CPL']) if r['spend_eur'] and r['channel'] != 'ALL' else 'n/a'} | {fmt('CPL', kk['Cost per qualified lead']) if r['spend_eur'] and r['channel'] != 'ALL' else 'n/a'} | {fmt('Session→lead CVR', kk['Session→lead CVR'])} |")
    L += ["", "Unpaid channels and the ALL row show CPL as n/a: unpaid costs (content, tooling) are not in this daily feed, and dividing paid spend by all leads would mix incompatible numerator and denominator. Blended CAC incl. non-media cost: `analytics/sql/05_blended_kpis.sql`.",
          "", f"## Anomalies (> ±{ANOMALY_REL:.0%} vs trailing {len(trail)}-week average, base ≥ {MIN_VOLUME})", ""]
    L += [f"- {x}" for x in anomalies] or ["- None"]
    L += ["", "## Budget pacing vs plan (paid media)", "", "| Channel | Plan (pro rata) | Actual | Deviation |", "|---|---:|---:|---:|"] + pacing
    L += ["", "## Data quality checks", ""] + ([f"- {x}" for x in quality] or ["- No issues found"])
    L += ["", "## Method", "", "Ratios are computed from summed numerators and denominators for the week (never averages of daily ratios).",
          "Anomaly flags are prompts for investigation, not conclusions; weekly volumes are small and noisy."]
    return "\n".join(x for x in L if x is not None) + "\n", out_rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    ap.add_argument("--week", help="week_start date (Monday), e.g. 2027-03-15; default: latest complete week")
    ap.add_argument("--out", type=Path, default=ROOT / "reports/weekly")
    ap.add_argument("--llm", action="store_true")
    a = ap.parse_args(argv)
    rows, bad = load(a.input)
    if not rows:
        print("No usable rows.", file=sys.stderr)
        return 2
    weeks = sorted({r["week_start"] for r in rows})
    complete = [w for w in weeks if len({r["date"] for r in rows if r["week_start"] == w}) == 7]
    week = a.week or (complete[-1] if complete else weeks[-1])
    try:
        md, out_rows = build(rows, week, bad)
    except KeyError:
        print(f"Week {week} not in data. Available: {weeks[0]} … {weeks[-1]}", file=sys.stderr)
        return 2
    if a.llm:
        draft = llm.ask("You summarise marketing reports. Use only numbers present in the report.", llm.load_prompt("weekly_report", report=md), effort="low")
        if draft:
            md = md.replace("## Headline", "## AI-drafted executive summary\n\n" + llm.AI_LABEL + "\n\n" + draft + "\n\n## Headline", 1)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / f"weekly-report_{week}.md").write_text(md, encoding="utf-8")
    with (a.out / f"weekly-report_{week}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
