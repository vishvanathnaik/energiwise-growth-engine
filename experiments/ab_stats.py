"""
A/B test statistics for EnergiWise experiments (two-arm, binary metrics).

  python3 experiments/ab_stats.py plan --baseline 0.023 --mde 0.20 --daily 240
  python3 experiments/ab_stats.py analyze --input experiments/data/SYNTHETIC_EXP-05_form_length.csv --guardrail booked
  python3 experiments/ab_stats.py peeking --sims 2000

Input CSV for `analyze` (one row per arm; first row = control):
  variant,visitors,conversions[,<guardrail column>...]

Method (pre-registered, fixed horizon):
  * Sample-ratio-mismatch (SRM) check: chi-square vs the planned split; p < 0.001 => do not interpret the test.
  * Primary metric: two-sided two-proportion z-test (pooled SE), alpha 0.05, plus 95 % CI of the absolute difference (unpooled SE).
  * Guardrail metrics: one-sided non-inferiority check against a margin (default: variant may not be worse by > 10 % relative).
  * Bayesian P(variant > control) with Beta(1,1) priors is reported as a readable supplement, not as the decision rule.
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import stats


# ----------------------------------------------------------------------------- planning
def sample_size_per_arm(p1: float, mde_rel: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Classic two-proportion sample size (two-sided), equal allocation."""
    if not (0 < p1 < 1) or mde_rel <= 0:
        raise ValueError("baseline must be in (0,1) and MDE > 0")
    p2 = p1 * (1 + mde_rel)
    if p2 >= 1:
        raise ValueError("baseline x (1+MDE) must stay below 1")
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    pbar = (p1 + p2) / 2
    n = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2
    return math.ceil(n)


def plan(baseline: float, mde_rel: float, daily_visitors: float, alpha=0.05, power=0.8, min_days=14) -> dict:
    n = sample_size_per_arm(baseline, mde_rel, alpha, power)
    raw_days = 2 * n / daily_visitors if daily_visitors > 0 else math.inf
    days = max(min_days, math.ceil(raw_days / 7) * 7)  # whole weeks: weekday/weekend mix in both arms
    return {"baseline": baseline, "mde_relative": mde_rel, "n_per_arm": n, "daily_visitors_in_test": daily_visitors,
            "days_needed": days, "weeks": days // 7, "feasible_in_8_weeks": days <= 56}


# ----------------------------------------------------------------------------- analysis
@dataclass
class Arm:
    name: str
    n: int
    x: int
    extra: dict

    @property
    def p(self):
        return self.x / self.n if self.n else float("nan")


def wilson(x, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def srm_check(arms: list[Arm], planned_split=None) -> dict:
    planned_split = planned_split or [1 / len(arms)] * len(arms)
    tot = sum(a.n for a in arms)
    exp = [tot * s for s in planned_split]
    chi2, p = stats.chisquare([a.n for a in arms], exp)
    return {"chi2": chi2, "p": p, "srm": p < 0.001}


def two_prop(c: Arm, v: Arm, alpha=0.05) -> dict:
    p_pool = (c.x + v.x) / (c.n + v.n)
    se_pool = math.sqrt(p_pool * (1 - p_pool) * (1 / c.n + 1 / v.n))
    diff = v.p - c.p
    z = diff / se_pool if se_pool else 0.0
    pval = 2 * (1 - stats.norm.cdf(abs(z)))
    se = math.sqrt(c.p * (1 - c.p) / c.n + v.p * (1 - v.p) / v.n)
    zc = stats.norm.ppf(1 - alpha / 2)
    return {"diff_abs": diff, "lift_rel": diff / c.p if c.p else float("nan"), "z": z, "p_value": pval,
            "ci_low": diff - zc * se, "ci_high": diff + zc * se}


def prob_better(c: Arm, v: Arm, draws=200_000, seed=7) -> float:
    rng = np.random.default_rng(seed)
    a = rng.beta(1 + c.x, 1 + c.n - c.x, draws)
    b = rng.beta(1 + v.x, 1 + v.n - v.x, draws)
    return float((b > a).mean())


def non_inferior(c_x, c_n, v_x, v_n, margin_rel=0.10, alpha=0.05) -> dict:
    """H0: p_v <= p_c*(1-margin). Passes if the one-sided lower bound of (p_v - p_c) is above -margin*p_c."""
    pc, pv = c_x / c_n, v_x / v_n
    se = math.sqrt(pc * (1 - pc) / c_n + pv * (1 - pv) / v_n)
    lower = (pv - pc) - stats.norm.ppf(1 - alpha) * se
    return {"control": pc, "variant": pv, "lower_bound": lower, "margin": -margin_rel * pc, "pass": lower > -margin_rel * pc}


def load_csv(path: Path) -> list[Arm]:
    try:
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
    except FileNotFoundError:
        sys.exit(f"Input not found: {path}")
    if len(rows) != 2:
        sys.exit("Expected exactly 2 rows (control first, then variant).")
    arms = []
    for r in rows:
        try:
            n, x = int(r["visitors"]), int(r["conversions"])
        except (KeyError, ValueError):
            sys.exit("Columns 'visitors' and 'conversions' must be integers.")
        if x > n or n <= 0:
            sys.exit(f"Invalid counts for {r.get('variant')}: conversions must be <= visitors and visitors > 0")
        extra = {k: int(v) for k, v in r.items() if k not in {"variant", "visitors", "conversions"} and v not in (None, "")}
        arms.append(Arm(r["variant"], n, x, extra))
    return arms


def analyze(arms: list[Arm], guardrails=(), margin=0.10, alpha=0.05) -> dict:
    c, v = arms
    srm = srm_check(arms)
    res = {"srm": srm, "control": c, "variant": v, "test": two_prop(c, v, alpha), "p_better": prob_better(c, v), "guardrails": {}}
    for g in guardrails:
        if g not in c.extra:
            raise KeyError(f"guardrail column '{g}' missing")
        res["guardrails"][g] = non_inferior(c.extra[g], c.n, v.extra[g], v.n, margin)
    t = res["test"]
    if srm["srm"]:
        decision = "INVALID - sample ratio mismatch; fix assignment/tracking before reading results"
    elif any(not x["pass"] for x in res["guardrails"].values()):
        decision = "DO NOT SHIP - guardrail not shown non-inferior"
    elif t["p_value"] < alpha and t["ci_low"] > 0:
        decision = "SHIP VARIANT - significant improvement, guardrails non-inferior"
    elif t["p_value"] < alpha and t["ci_high"] < 0:
        decision = "KEEP CONTROL - variant significantly worse"
    else:
        decision = "INCONCLUSIVE - keep control (or simpler option); effect smaller than detectable"
    res["decision"] = decision
    return res


def fmt_prob(p):
    return ">99.9%" if p > 0.999 else ("<0.1%" if p < 0.001 else f"{p:.1%}")


def format_report(res: dict, title="") -> str:
    c, v, t = res["control"], res["variant"], res["test"]
    cl, ch = wilson(c.x, c.n)
    vl, vh = wilson(v.x, v.n)
    out = [f"### {title}" if title else "", "",
           "| Arm | Visitors | Conversions | Rate | 95 % CI (Wilson) |", "|---|---:|---:|---:|---|",
           f"| {c.name} | {c.n:,} | {c.x:,} | {c.p:.2%} | {cl:.2%} – {ch:.2%} |",
           f"| {v.name} | {v.n:,} | {v.x:,} | {v.p:.2%} | {vl:.2%} – {vh:.2%} |", "",
           f"- SRM check: χ² = {res['srm']['chi2']:.2f}, p = {res['srm']['p']:.4f} → {'**MISMATCH**' if res['srm']['srm'] else 'OK'}",
           f"- Difference: {t['diff_abs']*100:+.2f} pp (relative {t['lift_rel']:+.1%}), 95 % CI {t['ci_low']*100:+.2f} to {t['ci_high']*100:+.2f} pp, p = {t['p_value']:.4f}",
           f"- Bayesian supplement: P(variant > control) = {fmt_prob(res['p_better'])}"]
    for g, r in res["guardrails"].items():
        out.append(f"- Guardrail `{g}`: control {r['control']:.2%} vs variant {r['variant']:.2%}; lower bound {r['lower_bound']*100:+.2f} pp vs margin {r['margin']*100:+.2f} pp → {'non-inferior ✓' if r['pass'] else '**not shown non-inferior ✗**'}")
    out.append(f"- **Decision (pre-registered rule): {res['decision']}**")
    return "\n".join(out)


# ----------------------------------------------------------------------------- peeking
def peeking_sim(sims=2000, days=28, daily=200, p=0.05, seed=11) -> dict:
    """A/A test (no true difference). Compare false-positive rate of one final look vs. stopping at the first daily p<0.05."""
    rng = np.random.default_rng(seed)
    fp_final = fp_peek = 0
    for _ in range(sims):
        a = rng.binomial(daily, p, days).cumsum()
        b = rng.binomial(daily, p, days).cumsum()
        n = daily * np.arange(1, days + 1)
        pool = (a + b) / (2 * n)
        se = np.sqrt(pool * (1 - pool) * 2 / n)
        z = np.where(se > 0, (b - a) / n / np.where(se > 0, se, 1), 0)
        sig = np.abs(z) > 1.96
        fp_peek += bool(sig.any())
        fp_final += bool(sig[-1])
    return {"sims": sims, "days": days, "false_positive_final_look": fp_final / sims, "false_positive_daily_peeking": fp_peek / sims}


# ----------------------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("plan")
    p1.add_argument("--baseline", type=float, required=True)
    p1.add_argument("--mde", type=float, required=True, help="relative minimum detectable effect, e.g. 0.2 = +20 %%")
    p1.add_argument("--daily", type=float, required=True, help="eligible visitors per day entering the test (both arms)")
    p2 = sub.add_parser("analyze")
    p2.add_argument("--input", type=Path, required=True)
    p2.add_argument("--guardrail", action="append", default=[])
    p2.add_argument("--margin", type=float, default=0.10)
    p3 = sub.add_parser("peeking")
    p3.add_argument("--sims", type=int, default=2000)
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        try:
            print(plan(a.baseline, a.mde, a.daily))
        except ValueError as e:
            sys.exit(str(e))
    elif a.cmd == "analyze":
        print(format_report(analyze(load_csv(a.input), a.guardrail, a.margin), a.input.stem))
    else:
        print(peeking_sim(a.sims))


if __name__ == "__main__":
    main()
