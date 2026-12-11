"""
AI-assisted workflow 2 — SEO content research brief.

Builds a content brief for one keyword from the project's own data: keyword research CSV (cluster siblings,
question keywords), existing articles (cannibalisation check), site routes (internal links), the source
register (citations for numbers) and optional SERP notes you paste in. Optional --llm drafts an outline.

  python3 automation/ai_workflows/seo_content_research.py --keyword "photovoltaik förderung 2027"
  python3 automation/ai_workflows/seo_content_research.py --id KW005 --serp-notes automation/ai_workflows/examples/serp_notes_EXAMPLE.txt
  python3 automation/ai_workflows/seo_content_research.py --id KW005 --llm

Output: seo/briefs/<slug>.md · Exit codes: 0 ok · 2 keyword/ID not found or input missing
Search volumes are NOT available offline: the brief says so instead of inventing numbers.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import llm  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
QUESTION = re.compile(r"^(wie|was|wann|welche|welcher|lohnt|kann|brauche|ab wann|wo|warum|ist|sind)\b|\?$")
STOP = set("der die das und oder für mit von zu im in am an auf ein eine einer eines ist sind wie was den dem des bei 2026 2027 – - |".split())
OUTLINES = {
    "informational": ["Kurze Antwort (2–3 Sätze, mit Quelle)", "Wie es funktioniert", "Rechenbeispiel mit offenen Annahmen", "Wovon es abhängt", "Typische Fehler / Mythen", "Häufige Fragen", "Nächster Schritt"],
    "commercial": ["Kurze Antwort mit Spanne (Quelle)", "Kostenbestandteile im Überblick", "Rechenbeispiel: mit und ohne Speicher", "Was den Preis treibt", "Worauf Sie bei Angeboten achten sollten", "Häufige Fragen", "Persönliche Rechnung anfordern"],
    "transactional": ["Was Sie hier bekommen", "So läuft es ab (Schritte)", "Was wir dafür von Ihnen brauchen", "Transparenz: Annahmen und Grenzen", "Häufige Fragen", "Formular / Termin"],
    "navigational": ["Direkte Antwort", "Verwandte Seiten", "Kontakt"],
}


def slugify(s: str) -> str:
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def tokens(s: str) -> set:
    return {t for t in re.findall(r"[a-zäöüß0-9]+", s.lower()) if t not in STOP}


def load_keywords():
    p = ROOT / "seo/keyword-research.csv"
    if not p.exists():
        sys.exit(print(f"missing {p}", file=sys.stderr) or 2)
    return list(csv.DictReader(p.open(encoding="utf-8")))


def load_articles():
    arts = []
    for f in sorted((ROOT / "seo/articles").glob("*.md")):
        fm = {}
        text = f.read_text(encoding="utf-8")
        if text.startswith("---"):
            for line in text.split("---", 2)[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    fm[k.strip()] = v.strip().strip('"')
        arts.append(fm)
    return arts


def load_sources():
    src = {}
    for line in (ROOT / "research/sources.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (S\d\d) \| (.+?) \| (https?://\S+) \|", line)
        if m:
            src[m.group(1)] = (m.group(2), m.group(3))
    return src


def site_routes():
    app = ROOT / "website/src/app"
    return sorted("/" + p.parent.relative_to(app).as_posix() for p in app.rglob("page.tsx")
                  if "[" not in p.as_posix() and p.parent != app and not any(x in p.as_posix() for x in ("danke", "tracking-demo", "impressum", "datenschutz")))


SOURCE_HINTS = {  # topic word -> source IDs in research/sources.md that back typical numbers
    "kosten": ["S12"], "preis": ["S12"], "speicher": ["S12", "S04"], "einspeis": ["S06"], "verguet": ["S06"],
    "strompreis": ["S10"], "stromkosten": ["S10"], "foerder": ["S06"], "photovoltaik": ["S01", "S12"], "solar": ["S01", "S12"],
}


def build_brief(target: dict, kws: list, arts: list, sources: dict, routes: list, serp_notes: str | None) -> str:
    cluster = [k for k in kws if k["topic_cluster"] == target["topic_cluster"] and k["keyword"] != target["keyword"]]
    cluster.sort(key=lambda k: -float(k["priority_score_0to100"] or 0))
    secondary = [k["keyword"] for k in cluster if not QUESTION.search(k["keyword"])][:6]
    faqs = [k["keyword"] for k in kws if QUESTION.search(k["keyword"]) and (tokens(k["keyword"]) & tokens(target["keyword"]) or k["topic_cluster"] == target["topic_cluster"])][:6]
    tt = tokens(target["keyword"])
    overlaps = []
    for a in arts:
        kw = a.get("primary_keyword", "")
        sec = a.get("secondary_keywords", "")
        jac = len(tt & tokens(kw)) / max(1, len(tt | tokens(kw)))
        if jac >= 0.5 or target["keyword"] in sec:
            overlaps.append((a.get("slug"), kw, round(jac, 2)))
    related = [a for a in arts if a.get("cluster") == target["topic_cluster"]]
    norm = slugify(target["keyword"])
    src_ids = sorted({s for w, ids in SOURCE_HINTS.items() if w in norm for s in ids})
    L = [f"# Content brief: {target['keyword']}", "",
         "> Generated by `automation/ai_workflows/seo_content_research.py` from project data. Search volume and difficulty are **not measured** —",
         "> validate in Google Keyword Planner / Search Console before prioritising.", "",
         "| Field | Value |", "|---|---|",
         f"| Keyword ID | {target['id']} |", f"| Intent / funnel | {target['search_intent']} / {target['funnel_stage']} |",
         f"| Cluster | {target['topic_cluster']} |", f"| Persona | {target['persona']} |",
         f"| Priority (internal estimate) | {target['priority_tier']} ({target['priority_score_0to100']}/100) |",
         f"| Recommended landing page | `{target['recommended_landing_page']}` |", "",
         "## Secondary keywords (same cluster, by internal priority)", ""] + [f"- {s}" for s in secondary or ["—"]] + [
         "", "## FAQ candidates (question-form keywords)", ""] + [f"- {q}" for q in faqs or ["— none in keyword set; collect from 'Ähnliche Fragen' in the SERP"]] + [
         "", "## Cannibalisation check", ""]
    if overlaps:
        L += [f"- ⚠ Existing article `{s}` targets “{k}” (token overlap {j}). Prefer updating that article or differentiate intent." for s, k, j in overlaps]
    else:
        L.append("- No existing article targets an overlapping primary keyword.")
    L += ["", f"## Suggested outline ({target['search_intent']})", ""] + [f"{i}. {h}" for i, h in enumerate(OUTLINES.get(target["search_intent"], OUTLINES["informational"]), 1)]
    L += ["", "## Internal links", "", f"- Primary CTA → `{target['recommended_landing_page']}`", "- Method page → `/methodik` (every calculated number)"]
    L += [f"- Related article → `/ratgeber/{a['slug']}`" for a in related if a.get("slug") not in {s for s, _, _ in overlaps}]
    L += [f"- Available routes: {', '.join(f'`{r}`' for r in routes)}"]
    L += ["", "## Sources for numbers (from `research/sources.md`)", ""]
    L += [f"- {i}: {sources[i][0]} — {sources[i][1]}" for i in src_ids if i in sources] or ["- No matching source in the register: research and add one before publishing any number."]
    L += ["", "## Claim rules (brand guidelines)", "",
          "- Every number has a source or a visible calculation; mark open points `[QUELLE PRÜFEN]`.",
          "- No absolute environmental claims (\"klimaneutral\", \"100 % grün\") without specific, verifiable basis.",
          "- Show savings with and without battery; state assumptions; no pressure or fake deadlines."]
    if serp_notes:
        words = Counter(w for line in serp_notes.splitlines() for w in tokens(line) if len(w) > 3 and w not in tt)
        L += ["", "## Terms competitors use in titles (from your SERP notes)", "",
              ", ".join(f"{w} ({n})" for w, n in words.most_common(12)) or "—"]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--keyword")
    g.add_argument("--id")
    ap.add_argument("--serp-notes", type=Path, help="text file with SERP titles you copied manually (one per line)")
    ap.add_argument("--out", type=Path, default=ROOT / "seo/briefs")
    ap.add_argument("--llm", action="store_true")
    a = ap.parse_args(argv)
    kws = load_keywords()
    if a.id:
        target = next((k for k in kws if k["id"].lower() == a.id.lower()), None)
    else:
        target = next((k for k in kws if k["keyword"].lower() == a.keyword.lower().strip()), None)
        if target is None:  # new keyword: create an ad-hoc row, nearest cluster by token overlap
            best = max(kws, key=lambda k: len(tokens(k["keyword"]) & tokens(a.keyword)))
            if not tokens(best["keyword"]) & tokens(a.keyword):
                print(f"'{a.keyword}' matches no cluster in seo/keyword-research.csv — add it there first.", file=sys.stderr)
                return 2
            target = {**best, "id": "NEW", "keyword": a.keyword.strip().lower(), "priority_tier": "unrated", "priority_score_0to100": "–"}
            print(f"[info] keyword not in research file; using nearest cluster '{best['topic_cluster']}' (from {best['id']}).", file=sys.stderr)
    if target is None:
        print("Keyword ID not found in seo/keyword-research.csv", file=sys.stderr)
        return 2
    notes = None
    if a.serp_notes:
        if not a.serp_notes.exists():
            print(f"SERP notes file not found: {a.serp_notes}", file=sys.stderr)
            return 2
        notes = a.serp_notes.read_text(encoding="utf-8")
    md = build_brief(target, kws, load_articles(), load_sources(), site_routes(), notes)
    if a.llm:
        draft = llm.ask("You draft SEO outlines in German for a fictional company. Never invent numbers or testimonials.",
                        llm.load_prompt("seo_content_research", brief=md))
        if draft:
            md += "\n## AI-drafted outline\n\n" + llm.AI_LABEL + "\n\n" + draft + "\n"
    a.out.mkdir(parents=True, exist_ok=True)
    path = a.out / f"{slugify(target['keyword'])}.md"
    path.write_text(md, encoding="utf-8")
    print(md)
    print(f"[written] {path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
