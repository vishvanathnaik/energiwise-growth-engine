"""
AI-assisted workflow 1 — competitor analysis.

Turns manually recorded competitor observations (research/competitor_audit_template.csv format) into a scored
matrix, per-dimension leaders and "white space" where nobody is strong. Optional --llm adds an AI-drafted
interpretation that is clearly labelled and constrained to the table.

  python3 automation/ai_workflows/competitor_analysis.py --input automation/ai_workflows/examples/competitor_observations_EXAMPLE.csv
  python3 automation/ai_workflows/competitor_analysis.py --input research/competitor_audit_template.csv --llm

Outputs: <out>/competitor_matrix.csv and <out>/competitor_analysis.md (default out: automation/ai_workflows/output)
Exit codes: 0 ok · 2 input error (missing file/columns, no complete rows)
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import llm  # noqa: E402

REQUIRED = ["competitor", "form_steps", "form_fields", "pricing_disclosure_1to5", "review_count", "review_rating",
            "blog_cadence_per_month", "pagespeed_mobile", "local_landing_pages", "meta_ads_active_count"]
DIMENSIONS = {
    "price_transparency": "Pricing disclosed on site",
    "low_friction": "Short lead form",
    "proof": "Verifiable reviews",
    "content": "Content cadence",
    "speed": "Mobile page speed",
    "local": "Local landing pages",
    "paid_social": "Paid social activity",
}


def num(v):
    v = (v or "").strip()
    if v == "" or v.lower().startswith("none"):
        return None
    try:
        return float(v.replace(",", "."))
    except ValueError:
        return None


def clamp(x):
    return max(1.0, min(5.0, x))


def score(r: dict) -> dict:
    """Transparent 1–5 scores; None where the observation is missing (never imputed)."""
    s = {}
    p = num(r["pricing_disclosure_1to5"])
    s["price_transparency"] = clamp(p) if p is not None else None
    steps, fields = num(r["form_steps"]), num(r["form_fields"])
    s["low_friction"] = clamp(5 - 0.25 * (fields - 4) - 0.5 * (steps - 1)) if steps is not None and fields is not None else None
    rc, rr = num(r["review_count"]), num(r["review_rating"])
    s["proof"] = (1.0 if rc == 0 else clamp(1 + math.log10(rc) * (rr or 0) / 4.0)) if rc is not None else None
    bc = num(r["blog_cadence_per_month"])
    s["content"] = clamp(1 + bc / 2) if bc is not None else None
    ps = num(r["pagespeed_mobile"])
    s["speed"] = clamp(ps / 20) if ps is not None else None
    lp = num(r["local_landing_pages"])
    s["local"] = clamp(1 + lp / 3) if lp is not None else None
    ma = num(r["meta_ads_active_count"])
    s["paid_social"] = clamp(1 + ma / 6) if ma is not None else None
    return {k: (round(v, 1) if v is not None else None) for k, v in s.items()}


def load(path: Path):
    if not path.exists():
        sys.exit(print(f"Input not found: {path}", file=sys.stderr) or 2)
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    missing = [c for c in REQUIRED if rows and c not in rows[0]]
    if not rows or missing:
        print(f"Input has no rows or misses columns: {missing}", file=sys.stderr)
        sys.exit(2)
    complete, incomplete = [], []
    for r in rows:
        observed = sum(1 for c in REQUIRED[1:] if (r.get(c) or "").strip())
        (complete if observed >= 4 else incomplete).append(r)
    return complete, incomplete


def analyse(complete):
    scored = [{"competitor": r["competitor"], **score(r)} for r in complete]
    leaders, white = {}, []
    competitors = [s for s in scored if "(own site)" not in s["competitor"]]
    for d in DIMENSIONS:
        vals = [(s[d], s["competitor"]) for s in competitors if s[d] is not None]
        if vals:
            best = max(vals)
            leaders[d] = best
            if best[0] <= 3.0:
                white.append(d)
    return scored, leaders, white


def render(scored, leaders, white, incomplete, src) -> str:
    fmt = lambda v: "–" if v is None else f"{v:.1f}"  # noqa: E731
    head = "| Company | " + " | ".join(DIMENSIONS.values()) + " |"
    L = ["# Competitor analysis", "", f"Source: `{src}` · scale 1–5 (higher = stronger) · missing observations shown as – and never imputed.", "",
         head, "|---|" + "---:|" * len(DIMENSIONS)]
    for s in scored:
        L.append(f"| {s['competitor']} | " + " | ".join(fmt(s[d]) for d in DIMENSIONS) + " |")
    L += ["", "## Leaders per dimension (competitors only)", ""]
    for d, (v, c) in leaders.items():
        L.append(f"- **{DIMENSIONS[d]}:** {c} ({v:.1f})")
    L += ["", "## White space (no competitor scores above 3.0)", ""]
    L += [f"- {DIMENSIONS[d]}" for d in white] or ["- none found in this data"]
    if incomplete:
        L += ["", "## Not scored (fewer than 4 observations)", ""] + [f"- {r['competitor']}" for r in incomplete]
    L += ["", "## Scoring rules", "",
          "- Price transparency = recorded 1–5 rating · Low friction = 5 − 0.25×(fields−4) − 0.5×(steps−1)",
          "- Proof = 1 + log10(review count) × rating ÷ 4 (no reviews = 1) · Content = 1 + posts per month ÷ 2",
          "- Speed = PageSpeed mobile ÷ 20 · Local = 1 + local pages ÷ 3 · Paid social = 1 + active Meta ads ÷ 6 (all clamped to 1–5)",
          "- A high *low-friction* score is not automatically good: shorter forms can lower lead quality (see experiments EXP-05)."]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "output")
    ap.add_argument("--llm", action="store_true", help="add an AI-drafted interpretation (needs `anthropic` + credentials)")
    a = ap.parse_args(argv)
    complete, incomplete = load(a.input)
    if not complete:
        print("No row has enough observations to score. Fill in the audit template first.", file=sys.stderr)
        return 2
    scored, leaders, white = analyse(complete)
    md = render(scored, leaders, white, incomplete, a.input)
    if a.llm:
        draft = llm.ask("You analyse competitor data for a fictional company. Use only the data given.",
                        llm.load_prompt("competitor_analysis", matrix=md, white_space=", ".join(DIMENSIONS[d] for d in white) or "none"))
        if draft:
            md += "\n## AI-drafted interpretation\n\n" + llm.AI_LABEL + "\n\n" + draft + "\n"
    a.out.mkdir(parents=True, exist_ok=True)
    with (a.out / "competitor_matrix.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["competitor", *DIMENSIONS])
        w.writeheader()
        w.writerows(scored)
    (a.out / "competitor_analysis.md").write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
