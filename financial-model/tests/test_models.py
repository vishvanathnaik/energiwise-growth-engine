"""python3 -m unittest discover -s financial-model/tests -v"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "financial-model"))
import financial_model as fm  # noqa: E402
from savings_model import DEFAULTS, calculate_savings  # noqa: E402

GRID = [dict(DEFAULTS, system_kwp=k, battery_kwh=b, annual_consumption_kwh=c, specific_yield=y)
        for k in (4, 8, 12.5) for b in (0, 5, 10, 16) for c in (2500, 4500, 8000) for y in (900, 950, 1050)]


class SavingsParityTests(unittest.TestCase):
    def test_worked_example_matches_published_numbers(self):
        pv = calculate_savings(**{**DEFAULTS, "battery_kwh": 0})
        both = calculate_savings(**DEFAULTS)
        self.assertEqual((pv["annualBenefit"], pv["simplePaybackYears"]), (1142, 10.2))
        self.assertEqual((both["annualBenefit"], both["simplePaybackYears"]), (1476, 10.9))
        self.assertLessEqual(both["selfConsumedKwh"], DEFAULTS["annual_consumption_kwh"] * 0.8)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_python_matches_typescript_on_grid(self):
        ts = ROOT / "website/src/lib/savings.ts"
        inputs = [dict(systemKwp=g["system_kwp"], batteryKwh=g["battery_kwh"], annualConsumptionKwh=g["annual_consumption_kwh"],
                       specificYield=g["specific_yield"], gridPriceCt=g["grid_price_ct"], feedInCt=g["feed_in_ct"],
                       pvPricePerKwp=g["pv_price_per_kwp"], batteryPricePerKwh=g["battery_price_per_kwh"]) for g in GRID]
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "savings.ts"
            src.write_text(ts.read_text(encoding="utf-8"), encoding="utf-8")
            runner = Path(d) / "run.ts"
            runner.write_text("import { calculateSavings } from './savings.ts';\n"
                              f"const inputs = {json.dumps(inputs)};\n"
                              "console.log(JSON.stringify(inputs.map((i) => calculateSavings(i))));\n", encoding="utf-8")
            out = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", str(runner)], capture_output=True, text=True, timeout=60)
            self.assertEqual(out.returncode, 0, out.stderr)
            ts_res = json.loads(out.stdout)
        for g, t in zip(GRID, ts_res):
            py = calculate_savings(**g)
            for k, v in t.items():
                self.assertAlmostEqual(py[k], v, places=6, msg=f"{k} differs for {g}")


class ModelInvariantTests(unittest.TestCase):
    def test_funnel_is_monotonic_and_capacity_respected(self):
        for s in fm.SCEN:
            p, r = fm.params(s), fm.run(fm.params(s))
            for t in range(12):
                self.assertGreaterEqual(r["leads"][t], r["booked"][t])
                self.assertGreaterEqual(r["booked"][t], r["held"][t])
                self.assertLessEqual(r["installs"][t], p["capacity"] + 1e-9)
                self.assertAlmostEqual(r["contribution"][t], r["gross_profit"][t] - r["spend"][t])
            sm = r["summary"]
            self.assertGreaterEqual(sm["cohort_contracts"] + 1e-9, sm["net_contracts_in_year"])  # lag cut-off
            self.assertAlmostEqual(sm["installs"] + sm["backlog_end"] + sum(r["net_contracts"][12 - int(p["install_lag"]):]),
                                   sm["net_contracts_in_year"], places=6)

    def test_scenarios_are_ordered(self):
        c = [fm.run(fm.params(s))["summary"]["cac_cohort"] for s in fm.SCEN]
        self.assertTrue(c[0] > c[1] > c[2])

    def test_higher_budget_raises_cac_through_elasticity(self):
        lv = [fm.run(fm.with_budget(fm.params("base"), b))["summary"]["cac_cohort"] for b in (20000, 30000, 40000)]
        self.assertTrue(lv[0] < lv[1] < lv[2])


@unittest.skipUnless(shutil.which("soffice"), "LibreOffice not installed")
class ExcelParityTests(unittest.TestCase):
    def test_excel_formulas_match_python_for_all_scenarios(self):
        from openpyxl import load_workbook
        fm.build_excel({s: fm.run(fm.params(s)) for s in fm.SCEN})
        src = ROOT / "financial-model/EnergiWise_financial_model.xlsx"
        for s in fm.SCEN:
            with tempfile.TemporaryDirectory() as d:
                wb = load_workbook(src)
                wb["Model"]["C2"] = s
                tmp = Path(d) / "in.xlsx"
                wb.save(tmp)
                outd = Path(d) / "out"
                subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", str(outd), str(tmp)],
                               capture_output=True, timeout=180)
                m = load_workbook(outd / "in.xlsx", data_only=True)["Model"]
                py = fm.run(fm.params(s))["summary"]
                self.assertAlmostEqual(m["O12"].value, py["leads"], places=4, msg=s)
                self.assertAlmostEqual(m["O16"].value, py["net_contracts_in_year"], places=4, msg=s)
                self.assertAlmostEqual(m["C29"].value, py["cac_cohort"], places=4, msg=s)
                self.assertAlmostEqual(m["C32"].value, py["cohort_contribution"], places=2, msg=s)
                self.assertAlmostEqual(m["O20"].value, py["revenue_recognised"], places=2, msg=s)


if __name__ == "__main__":
    unittest.main()
