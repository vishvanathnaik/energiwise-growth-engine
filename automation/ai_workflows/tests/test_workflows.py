"""python3 -m unittest discover -s automation/ai_workflows/tests -v   (no network, no API key needed)"""
import contextlib
import io
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import competitor_analysis as ca  # noqa: E402
import llm  # noqa: E402
import seo_content_research as seo  # noqa: E402
import weekly_report as wr  # noqa: E402

EXAMPLE = HERE / "examples/competitor_observations_EXAMPLE.csv"


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*a)


def fake_anthropic(behaviour):
    """Minimal stand-in for the `anthropic` package: same exception names the client code catches."""
    m = types.ModuleType("anthropic")

    class APIStatusError(Exception):
        status_code = 500
        message = "err"

    for name in ["AuthenticationError", "PermissionDeniedError", "NotFoundError", "RateLimitError", "BadRequestError"]:
        setattr(m, name, type(name, (APIStatusError,), {}))
    m.APIStatusError = APIStatusError
    m.APIConnectionError = type("APIConnectionError", (Exception,), {})

    class Client:
        def __init__(self):
            self.beta = types.SimpleNamespace(messages=types.SimpleNamespace(create=self.create))

        def create(self, **kw):
            self.kw = kw
            return behaviour(m, kw)

    m.Anthropic = Client
    return m


def reply(text, stop="end_turn"):
    return types.SimpleNamespace(stop_reason=stop, content=[types.SimpleNamespace(type="thinking", thinking=""), types.SimpleNamespace(type="text", text=text)])


class CompetitorTests(unittest.TestCase):
    def test_scores_bounded_and_missing_not_imputed(self):
        complete, incomplete = ca.load(EXAMPLE)
        scored, leaders, white = ca.analyse(complete)
        self.assertEqual([r["competitor"] for r in incomplete], ["Competitor D (EXAMPLE)"])
        own = next(s for s in scored if "own site" in s["competitor"])
        self.assertIsNone(own["speed"])  # pagespeed blank -> not imputed
        for s in scored:
            for d in ca.DIMENSIONS:
                self.assertTrue(s[d] is None or 1 <= s[d] <= 5)
        self.assertIn("price_transparency", white)
        self.assertNotIn("EnergiWise (own site)", [c for _, c in leaders.values()])  # own site excluded from leaders

    def test_blank_template_exits_2(self):
        with tempfile.TemporaryDirectory() as d:
            rc = quiet(ca.main, ["--input", str(HERE.parents[1] / "research/competitor_audit_template.csv"), "--out", d])
        self.assertEqual(rc, 2)


class SeoTests(unittest.TestCase):
    def test_brief_contains_required_sections_and_no_volumes(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(quiet(seo.main, ["--id", "KW005", "--out", d]), 0)
            md = next(Path(d).glob("*.md")).read_text(encoding="utf-8")
        for h in ["## Secondary keywords", "## Cannibalisation check", "## Internal links", "## Sources for numbers", "not measured"]:
            self.assertIn(h, md)
        self.assertIn("S12", md)

    def test_cannibalisation_detected_for_existing_article_keyword(self):
        with tempfile.TemporaryDirectory() as d:
            quiet(seo.main, ["--keyword", "lohnt sich ein stromspeicher", "--out", d])
            md = next(Path(d).glob("*.md")).read_text(encoding="utf-8")
        self.assertIn("stromspeicher-lohnt-sich", md)
        self.assertIn("⚠", md)

    def test_unknown_topic_exits_2(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(quiet(seo.main, ["--keyword", "xyz quantum", "--out", d]), 2)


class WeeklyTests(unittest.TestCase):
    def test_report_reconciles_with_input_and_uses_paid_only_cpl(self):
        rows, _ = wr.load(wr.DEFAULT_INPUT)
        md, out = wr.build(rows, "2027-03-22", 0)
        week = [r for r in rows if r["week_start"] == "2027-03-22"]
        all_row = next(r for r in out if r["channel"] == "ALL")
        self.assertAlmostEqual(all_row["leads"], sum(r["leads"] for r in week), places=6)
        paid = [r for r in week if r["channel"].startswith("paid")]
        cpl = sum(r["spend_eur"] for r in paid) / sum(r["leads"] for r in paid)
        self.assertIn(f"CPL €{cpl:,.0f}", md)
        self.assertIn("SYNTHETIC", md)

    def test_missing_week_exits_2(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(quiet(wr.main, ["--week", "2030-01-01", "--out", d]), 2)

    def test_detects_spend_without_clicks(self):
        rows, _ = wr.load(wr.DEFAULT_INPUT)
        r = next(x for x in rows if x["week_start"] == "2027-03-22" and x["channel"] == "paid_search")
        r["clicks"] = 0
        md, _ = wr.build(rows, "2027-03-22", 0)
        self.assertIn("spend without clicks", md)


class LlmTests(unittest.TestCase):
    def test_missing_package_returns_none(self):
        with mock.patch.dict(sys.modules, {"anthropic": None}):
            self.assertIsNone(quiet(llm.ask, "s", "u"))

    def test_errors_degrade_gracefully(self):
        for err in ["AuthenticationError", "RateLimitError", "APIConnectionError", "NotFoundError"]:
            fake = fake_anthropic(lambda m, kw, e=err: (_ for _ in ()).throw(getattr(m, e)()))
            with mock.patch.dict(sys.modules, {"anthropic": fake}):
                self.assertIsNone(quiet(llm.ask, "s", "u"), err)

    def test_refusal_returns_none_and_success_returns_text(self):
        with mock.patch.dict(sys.modules, {"anthropic": fake_anthropic(lambda m, kw: reply("", "refusal"))}):
            self.assertIsNone(quiet(llm.ask, "s", "u"))
        captured = {}

        def ok(m, kw):
            captured.update(kw)
            return reply("Draft text")
        with mock.patch.dict(sys.modules, {"anthropic": fake_anthropic(ok)}):
            self.assertEqual(quiet(llm.ask, "s", "u"), "Draft text")
        self.assertEqual(captured["model"], llm.DEFAULT_MODEL)
        self.assertEqual(captured["fallbacks"], "default")
        self.assertNotIn("api_key", captured)

    def test_ai_section_is_labelled_in_report(self):
        with mock.patch.dict(sys.modules, {"anthropic": fake_anthropic(lambda m, kw: reply("Summary."))}), tempfile.TemporaryDirectory() as d:
            quiet(wr.main, ["--week", "2027-03-22", "--out", d, "--llm"])
            md = next(Path(d).glob("*.md")).read_text(encoding="utf-8")
        self.assertIn(llm.AI_LABEL, md)
        self.assertLess(md.index("AI-drafted"), md.index("## Headline"))

    def test_prompts_have_no_unfilled_placeholders(self):
        self.assertNotIn("{{", llm.load_prompt("weekly_report", report="x"))
        self.assertNotIn("{{", llm.load_prompt("competitor_analysis", matrix="x", white_space="y"))
        self.assertNotIn("{{", llm.load_prompt("seo_content_research", brief="x"))


if __name__ == "__main__":
    unittest.main()
