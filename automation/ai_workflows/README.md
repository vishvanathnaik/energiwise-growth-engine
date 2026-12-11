# AI-assisted workflows

Three reusable workflows that do the repetitive analysis **deterministically and offline**, and can optionally add a
language-model draft on top. Without `--llm` (the default) nothing leaves your machine and no account is needed.

| Workflow | Input | Output | Offline logic |
|---|---|---|---|
| `competitor_analysis.py` | Manual audit CSV (`research/competitor_audit_template.csv` format) | `output/competitor_matrix.csv`, `output/competitor_analysis.md` | 1–5 scores on 7 dimensions with published formulas, leaders, white space, incomplete-row report |
| `seo_content_research.py` | Keyword or keyword ID; optional SERP notes you copied | `seo/briefs/<slug>.md` | Cluster siblings, FAQ candidates, cannibalisation check against existing articles, outline by intent, internal links from real routes, sources from the register |
| `weekly_report.py` | Daily performance CSV (GA4/ads/CRM export shape) | `reports/weekly/weekly-report_<week>.md/.csv` | WoW and 4-week comparisons, anomaly flags, pacing vs plan, data-quality checks |

## Run

```bash
python3 automation/ai_workflows/competitor_analysis.py --input automation/ai_workflows/examples/competitor_observations_EXAMPLE.csv
python3 automation/ai_workflows/seo_content_research.py --id KW005 --serp-notes automation/ai_workflows/examples/serp_notes_EXAMPLE.txt
python3 automation/ai_workflows/weekly_report.py --week 2027-03-22
python3 -m unittest discover -s automation/ai_workflows/tests -v     # 13 tests, no network, no key
```

Example outputs: `examples/` holds inputs; `output/competitor_analysis.md`, `seo/briefs/photovoltaik-rechner.md` and
`reports/weekly/weekly-report_2027-03-29.md` are generated outputs you can open.

**The competitor example file is invented** ("Competitor A–D (EXAMPLE)") to demonstrate the scoring. It says nothing about
real companies. Real use: fill `research/competitor_audit_template.csv` from live websites, the Google Ads Transparency
Center and the Meta Ad Library; the blank template is rejected with exit code 2 until enough fields are filled.

## Optional LLM step (`--llm`)

```bash
pip install anthropic
ant auth login            # or export ANTHROPIC_API_KEY=... in your own shell — never in a file in this repo
python3 automation/ai_workflows/weekly_report.py --llm
```

- `llm.py` uses the official Anthropic SDK; model `claude-opus-5-5` (override with `EW_LLM_MODEL`), explicit `effort`,
  server-side refusal fallback enabled. The code never reads, prints or stores a key — the SDK resolves credentials.
- Prompts live in `prompts/*.md` so they can be reviewed and versioned like code. Each prompt restricts the model to
  the data in the report, forbids invented numbers/testimonials and repeats the claim rules.
- AI text is inserted under a fixed label: *"AI draft — verify every claim before use"*.
- Any failure (package missing, no credentials, rate limit, network, refusal) prints one line to stderr and the
  workflow still writes its full offline output. Exit codes do not change.
- Cost: each run is one request. Weekly report uses `effort="low"`; the others `medium`.

## Error handling and exit codes

| Code | Meaning |
|---|---|
| 0 | Output written |
| 2 | Input problem: file missing, required columns missing, nothing scorable, unknown keyword/week (message on stderr) |

## Scheduling (proposed)

The weekly report is designed to run every Monday 07:00 on the previous complete week (cron, GitHub Actions or a Make
scenario that drops the export into `data/` first). Nothing is scheduled in this repository.
