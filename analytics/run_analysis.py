"""
Run the EnergiWise analytics pipeline on SYNTHETIC data.

1. Load CSVs from data/synthetic into SQLite (analytics/output/energiwise.db)
2. Execute every analytics/sql/*.sql query and export results as Looker-Studio-ready CSVs
3. Cross-validate key SQL metrics against an independent pandas computation (fails loudly on mismatch)
4. Build the self-contained interactive dashboard (analytics/dashboard/index.html)

Usage: python3 analytics/run_analysis.py
"""
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SYN = ROOT / "data" / "synthetic"
SQL = ROOT / "analytics" / "sql"
OUT = ROOT / "analytics" / "output"
LOOKER = OUT / "looker-studio"
DASH = ROOT / "analytics" / "dashboard"


def load(con):
    con.executescript((SQL / "00_schema.sql").read_text())
    for table, f in [("daily_marketing_performance", "SYNTHETIC_daily_marketing_performance.csv"), ("leads", "SYNTHETIC_leads.csv"), ("non_media_costs", "SYNTHETIC_non_media_costs.csv")]:
        df = pd.read_csv(SYN / f)
        for c in df.select_dtypes(bool).columns:
            df[c] = df[c].astype(int)
        con.execute(f"DELETE FROM {table}")
        df.to_sql(table, con, if_exists="append", index=False)
    return pd.read_csv(SYN / "SYNTHETIC_daily_marketing_performance.csv"), pd.read_csv(SYN / "SYNTHETIC_leads.csv"), pd.read_csv(SYN / "SYNTHETIC_non_media_costs.csv")


def run_queries(con):
    results = {}
    for f in sorted(SQL.glob("0[1-9]_*.sql")):
        df = pd.read_sql_query(f.read_text(), con)
        results[f.stem] = df
        df.insert(0, "data_label", "SYNTHETIC")
        df.to_csv(LOOKER / f"{f.stem}.csv", index=False)
    return results


def cross_validate(res, daily, leads, nonmedia):
    """Independent pandas re-computation of headline metrics. Any mismatch -> exit 1."""
    checks = []
    ch = res["01_channel_performance"].set_index("channel")
    ps = daily[daily.channel == "paid_search"]
    checks.append(("paid_search CTR", ch.loc["paid_search", "ctr"], round(ps.clicks.sum() / ps.impressions.sum(), 4)))
    checks.append(("paid_search CPC", ch.loc["paid_search", "cpc_eur"], round(ps.spend_eur.sum() / ps.clicks.sum(), 2)))
    so = daily[daily.channel == "paid_social"]
    checks.append(("paid_social CPM", ch.loc["paid_social", "cpm_eur"], round(1000 * so.spend_eur.sum() / so.impressions.sum(), 2)))
    checks.append(("paid_social CPL", ch.loc["paid_social", "cpl_eur"], round(so.spend_eur.sum() / so.leads.sum(), 2)))
    checks.append(("organic CPL is NULL (no spend)", ch.loc["organic_search", "cpl_eur"] if not pd.isna(ch.loc["organic_search", "cpl_eur"]) else "NULL", "NULL"))
    b = res["05_blended_kpis"].iloc[0]
    total_cost = daily.spend_eur.sum() + nonmedia.amount_eur.sum()
    checks.append(("blended CAC", b["blended_cac_eur"], round(total_cost / daily.contracts.sum(), 0)))
    # Reconciliation: lead-level table must sum to daily aggregates
    checks.append(("leads reconcile", int(daily.leads.sum()), len(leads)))
    checks.append(("contracts reconcile", int(daily.contracts.sum()), int(leads.contract_signed.sum())))
    checks.append(("revenue reconcile", round(daily.revenue_eur.sum(), 0), round(leads.contract_value_eur.sum(), 0)))
    fn = res["02_funnel"].set_index("step_no")
    checks.append(("funnel contracts step", int(fn.loc[6, "volume"]), int(daily.contracts.sum())))
    # Funnel chain must be monotonically non-increasing (strict subsets)
    vols = list(fn.volume)
    checks.append(("funnel monotonic", all(a >= b for a, b in zip(vols, vols[1:])), True))
    ok = True
    for name, a, b in checks:
        same = (a == b) if not isinstance(a, (float, np.floating)) else abs(float(a) - float(b)) < 1e-6
        ok &= bool(same)
        print(f"  [{'PASS' if same else 'FAIL'}] {name}: sql={a} pandas={b}")
    return ok


def build_dashboard(daily, leads, nonmedia):
    cube = (daily.groupby(["week_start", "channel", "campaign", "region"], as_index=False)
            .agg(spend=("spend_eur", "sum"), impr=("impressions", "sum"), clicks=("clicks", "sum"), sessions=("sessions", "sum"),
                 calc=("calculator_completes", "sum"), fs=("lead_form_starts", "sum"), leads=("leads", "sum"), q=("qualified_leads", "sum"),
                 cb=("consultations_booked", "sum"), ch=("consultations_held", "sum"), c=("contracts", "sum"), rev=("revenue_eur", "sum")))
    paid = cube.channel.isin(["paid_search", "paid_social"])
    for col in ["spend", "impr", "clicks"]:
        cube[col] = cube[col].where(paid, None)  # keep NULL semantics for unpaid channels
    grades = leads.groupby("lead_grade").agg(leads=("lead_id", "count"), cons=("consultation_booked", "sum"), held=("consultation_held", "sum"), contracts=("contract_signed", "sum")).reset_index()
    payload = {
        "label": "SYNTHETIC",
        "generated_note": "Simulated Q1 2027 launch for the fictional EnergiWise GmbH. Not measured performance.",
        "rows": json.loads(cube.round(2).to_json(orient="records")),
        "grades": json.loads(grades.to_json(orient="records")),
        "nonmedia_total": float(nonmedia.amount_eur.sum()),
        "targets": {"cac": 1600, "cpl_search": 90, "consults_q1": 240},
    }
    tpl = (DASH / "template.html").read_text(encoding="utf-8")
    (DASH / "index.html").write_text(tpl.replace("/*__DATA__*/null", json.dumps(payload, separators=(",", ":"))), encoding="utf-8")
    (DASH / "data.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True); LOOKER.mkdir(parents=True, exist_ok=True)
    db = OUT / "energiwise.db"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    daily, leads, nonmedia = load(con)
    res = run_queries(con)
    for k in ["01_channel_performance", "02_funnel", "05_blended_kpis", "06_lead_score_calibration"]:
        print(f"\n== {k} ==\n{res[k].drop(columns='data_label').to_string(index=False)}")
    print("\nCross-validation (SQL vs pandas):")
    ok = cross_validate(res, daily, leads, nonmedia)
    build_dashboard(daily, leads, nonmedia)
    print(f"\nLooker Studio CSVs: {len(list(LOOKER.glob('*.csv')))} files in {LOOKER.relative_to(ROOT)}")
    print("Dashboard:", (DASH / "index.html").relative_to(ROOT))
    con.close()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
