"""
Build the power plan for the 6 planned experiments and run sample analyses on SYNTHETIC test data.

  python3 experiments/run_sample_analysis.py

Writes:
  experiments/output/power-plan.csv         sample size + duration per test at the synthetic Q1 traffic level
  experiments/data/SYNTHETIC_*.csv          simulated test results (true effects chosen by us, stated below)
  experiments/output/sample-analysis.md     analysis report incl. SRM, guardrails, peeking simulation

Every number in the sample analyses is SIMULATED. Uplifts are the parameters we fed in; they say nothing about real users.
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from ab_stats import Arm, analyze, format_report, peeking_sim, plan  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT, DATA = ROOT / "experiments/output", ROOT / "experiments/data"
rng = np.random.default_rng(20270301)


def baselines():
    rows = list(csv.DictReader((ROOT / "data/synthetic/SYNTHETIC_daily_marketing_performance.csv").open(encoding="utf-8")))
    s = lambda k: sum(float(r[k]) for r in rows)  # noqa: E731
    days = len({r["date"] for r in rows})
    leads = list(csv.DictReader((ROOT / "data/synthetic/SYNTHETIC_leads.csv").open(encoding="utf-8")))
    booked = sum(r["consultation_booked"] == "True" for r in leads)
    return dict(days=days, sessions_day=s("sessions") / days, form_starts_day=s("lead_form_starts") / days,
                calc_starts_day=s("calculator_starts") / days,
                calc_completes_day=s("calculator_completes") / days,
                calc_to_form_ASSUMED=0.20,  # not observable in the synthetic data (steps not linked per user) -> labelled assumption
                form_start_rate=s("lead_form_starts") / s("sessions"), form_completion=s("leads") / s("lead_form_starts"),
                calc_completion=s("calculator_completes") / s("calculator_starts"), lead_to_booked=booked / len(leads))


# (id, name, unit entering test, baseline key, daily key, traffic share, MDE options)
TESTS = [
    ("EXP-01", "Hero headline (pooled entry pages)", "home + segment-LP sessions", "form_start_rate", "sessions_day", 0.60, [0.15, 0.25]),
    ("EXP-02", "Savings messaging (two-sided)", "calculator completers", "calc_to_form_ASSUMED", "calc_completes_day", 1.0, [0.15, 0.25]),
    ("EXP-03", "Verifiable proof block", "service-page sessions", "form_start_rate", "sessions_day", 0.40, [0.15, 0.25]),
    ("EXP-04", "CTA language", "all sessions", "form_start_rate", "sessions_day", 1.0, [0.10, 0.20]),
    ("EXP-05", "Form length 3 vs 2 steps", "form starters", "form_completion", "form_starts_day", 1.0, [0.15, 0.25]),
    ("EXP-06", "Product presentation /preise", "pricing sessions", "form_start_rate", "sessions_day", 0.15, [0.20, 0.30]),
]


def power_plan(b):
    rows = []
    for tid, name, unit, base_key, day_key, share, mdes in TESTS:
        for m in mdes:
            p = plan(b[base_key], m, b[day_key] * share)
            rows.append({"test": tid, "name": name, "unit": unit, "baseline_metric": base_key, "baseline": round(b[base_key], 4),
                         "traffic_share_assumed": share, "daily_units": round(b[day_key] * share, 1), "mde_relative": m,
                         "n_per_arm": p["n_per_arm"], "days_needed": p["days_needed"], "feasible_in_8_weeks": p["feasible_in_8_weeks"]})
    return rows


def sim_csv(name, arms, guard=None):
    """arms: list of (variant, visitors, p_primary, p_guard)."""
    rows = []
    for v, n, p, g in arms:
        x = int(rng.binomial(n, p))
        r = {"variant": v, "visitors": n, "conversions": x}
        if guard:
            r[guard] = int(rng.binomial(n, g))
        rows.append(r)
    path = DATA / f"SYNTHETIC_{name}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return path, [Arm(r["variant"], r["visitors"], r["conversions"], {k: r[k] for k in r if k not in {"variant", "visitors", "conversions"}}) for r in rows]


def interpret_exp05(r):
    t, g = r["test"], r["guardrails"]["booked"]
    prim = (f"Primary metric: completion {t['lift_rel']:+.0%} relative, CI {t['ci_low']*100:+.1f} to {t['ci_high']*100:+.1f} pp — "
            + ("significant." if t["p_value"] < 0.05 else "not significant at this sample size."))
    guard = (f"Guardrail: bookings per form starter {g['control']:.1%} → {g['variant']:.1%}. The simulated *true* drop was only 1 pp; "
             "with ~760 starters per arm the non-inferiority bound cannot rule out a larger loss, so the rule blocks shipping."
             if not g["pass"] else
             f"Guardrail: bookings per form starter {g['control']:.1%} → {g['variant']:.1%}, non-inferior within the 20 % margin.")
    return ("Interpretation: " + prim + " " + guard + " This is the scenario the guardrail exists for: a shorter form can win on "
            "completions while sending sales leads that book less. Next step would be a longer run or a variant that moves the "
            "removed questions into the booking confirmation, not a launch.")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    b = baselines()
    pp = power_plan(b)
    with (OUT / "power-plan.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pp[0].keys()))
        w.writeheader()
        w.writerows(pp)

    # --- simulated tests. True parameters are stated so nobody mistakes the outcome for a finding.
    fc = b["form_completion"]
    p5, a5 = sim_csv("EXP-05_form_length", [("control_3_steps", 760, fc, 0.13), ("variant_2_steps", 760, fc * 1.20, 0.12)], guard="booked")
    p4, a4 = sim_csv("EXP-04_cta_language", [("control_beratung_buchen", 10_500, b["form_start_rate"], None),
                                             ("variant_persoenliche_rechnung", 10_500, b["form_start_rate"] * 1.05, None)])
    p0, a0 = sim_csv("SRM_example_broken_split", [("control", 11_200, 0.057, None), ("variant", 9_850, 0.057, None)])
    r5 = analyze(a5, ["booked"], margin=0.20)
    r4 = analyze(a4)
    r0 = analyze(a0)
    pk = peeking_sim(2000)

    L = ["# Sample experiment analysis — SYNTHETIC", "",
         "> All results below come from **simulated** data. We chose the true effects ourselves (stated per test), so the",
         "> outputs only demonstrate that the analysis pipeline and decision rules work. They are **not** evidence of any real uplift.", "",
         "## 1. Baselines from the synthetic Q1 dataset", "",
         f"- Sessions/day: {b['sessions_day']:.0f} · lead-form starts/day: {b['form_starts_day']:.1f} · calculator starts/day: {b['calc_starts_day']:.1f}",
         f"- Form-start rate (starts ÷ sessions): {b['form_start_rate']:.2%} · form completion (leads ÷ starts): {b['form_completion']:.1%}",
         f"- Calculator completion: {b['calc_completion']:.1%} · lead → consultation booked: {b['lead_to_booked']:.1%}",
         f"- Form start among calculator completers: **{b['calc_to_form_ASSUMED']:.0%} — ASSUMPTION** (the synthetic data does not link these steps per user)", "",
         "## 2. Power plan (α = 0.05 two-sided, power 80 %, 50/50 split, whole weeks, min. 14 days)", "",
         "Traffic share per page group is an ASSUMPTION (the synthetic data has no page-level split): entry pages 60 %, service pages 40 %, /preise 15 %.", "", "| Test | Unit | Baseline | MDE (rel.) | n per arm | Days | ≤ 8 weeks? |", "|---|---|---:|---:|---:|---:|:---:|"]
    for r in pp:
        L.append(f"| {r['test']} {r['name']} | {r['unit']} (~{r['daily_units']}/day) | {r['baseline']:.2%} | {r['mde_relative']:.0%} | {r['n_per_arm']:,} | {r['days_needed']} | {'✓' if r['feasible_in_8_weeks'] else '✗'} |")
    L += ["", "**Reading:** at the Q1 traffic level, only large effects are detectable in a reasonable time. Small copy tweaks",
          "(≈ 5–10 % relative) would need many months. Consequences for the roadmap: test bold alternatives, prefer metrics high in the",
          "funnel or with high baselines (form completion), pool paid + organic traffic, and do not run overlapping tests on the same page.", "",
          "## 3. EXP-05 form length (simulated true effect: completion ×1.20; booked/starter 13 % → 12 %)", "",
          format_report(r5, p5.stem), "",
          interpret_exp05(r5), "",
          "## 4. EXP-04 CTA language (simulated true effect: ×1.05, i.e. small)", "",
          format_report(r4, p4.stem), "",
          "Interpretation: a 5 % relative effect is below the detectable size for this sample, so the expected outcome is",
          "*inconclusive*. That is the correct answer, not a failure — the rule says keep control.", "",
          "## 5. SRM example (planned 50/50, observed 53/47)", "",
          format_report(r0, p0.stem), "",
          "A sample-ratio mismatch usually means broken assignment, bots, or a tracking tag firing in one arm only. Results are not read.", "",
          "## 6. Why we do not peek (A/A simulation, no true difference)", "",
          f"- {pk['sims']:,} simulated A/A tests, {pk['days']} days × 200 visitors/arm/day, 5 % baseline",
          f"- False-positive rate with one look at the planned end: **{pk['false_positive_final_look']:.1%}** (≈ the 5 % we accept)",
          f"- False-positive rate if we stop at the first daily p < 0.05: **{pk['false_positive_daily_peeking']:.1%}**", "",
          "Hence: fixed horizon set in advance, or a sequential method (e.g. alpha spending / always-valid p-values) if early stopping is needed.", "",
          "## 7. Statistical limitations", "",
          "- Low volume: high-ticket B2C (≈ 11 leads/day in the synthetic data) cannot support many concurrent tests; prioritise.",
          "- The business outcome (signed contract) happens weeks later and is rarer still; primary metrics are proxies (form start/completion). Guardrails on lead quality and booking rate guard against optimising for low-quality leads.",
          "- Multiple metrics/variants inflate false positives — one primary metric per test, pre-registered.",
          "- Novelty effects and seasonality (spring demand peak for solar) — run whole weeks and avoid comparing across seasons.",
          "- Users switch devices; cookie-based assignment under-counts returning visitors. Consent refusals remove a share of users from measurement — compare consent rates between arms as an extra SRM-style check.",
          "- Bayesian P(variant > control) is shown for readability but is not the decision rule; it is not a probability that the uplift is large."]
    (OUT / "sample-analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
