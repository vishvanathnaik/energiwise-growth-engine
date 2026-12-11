"""python3 -m unittest discover -s experiments/tests -v"""
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ab_stats import Arm, analyze, non_inferior, plan, sample_size_per_arm, srm_check, two_prop, wilson  # noqa: E402


class StatsTests(unittest.TestCase):
    def test_z_test_matches_chi_square_without_continuity_correction(self):
        c, v = Arm("c", 5000, 250, {}), Arm("v", 5000, 300, {})
        chi2, p, _, _ = stats.chi2_contingency([[250, 4750], [300, 4700]], correction=False)
        self.assertAlmostEqual(two_prop(c, v)["p_value"], p, places=10)

    def test_sample_size_reproduces_power_by_simulation(self):
        n = sample_size_per_arm(0.05, 0.20)
        self.assertTrue(7_500 < n < 8_500, n)  # textbook value for 5 % -> 6 % is ~8,150 per arm
        rng = np.random.default_rng(1)
        hits = 0
        for _ in range(1500):
            a, b = rng.binomial(n, 0.05), rng.binomial(n, 0.06)
            hits += two_prop(Arm("c", n, a, {}), Arm("v", n, b, {}))["p_value"] < 0.05
        self.assertAlmostEqual(hits / 1500, 0.80, delta=0.04)

    def test_wilson_interval_contains_estimate_and_is_bounded(self):
        lo, hi = wilson(0, 50)
        self.assertEqual(round(lo, 10), 0.0)
        self.assertGreater(hi, 0)
        lo, hi = wilson(30, 100)
        self.assertTrue(lo < 0.30 < hi)

    def test_srm_detects_broken_split_only(self):
        self.assertFalse(srm_check([Arm("c", 10_000, 0, {}), Arm("v", 10_050, 0, {})])["srm"])
        self.assertTrue(srm_check([Arm("c", 10_000, 0, {}), Arm("v", 9_000, 0, {})])["srm"])

    def test_non_inferiority(self):
        self.assertTrue(non_inferior(1300, 10_000, 1290, 10_000, 0.10)["pass"])
        self.assertFalse(non_inferior(130, 1000, 90, 1000, 0.10)["pass"])

    def test_decision_rules(self):
        same = analyze([Arm("c", 5000, 250, {}), Arm("v", 5000, 252, {})])
        self.assertTrue(same["decision"].startswith("INCONCLUSIVE"))
        win = analyze([Arm("c", 5000, 250, {"g": 600}), Arm("v", 5000, 330, {"g": 600})], ["g"])
        self.assertTrue(win["decision"].startswith("SHIP"))
        bad = analyze([Arm("c", 5000, 250, {"g": 600}), Arm("v", 5000, 330, {"g": 450})], ["g"])
        self.assertTrue(bad["decision"].startswith("DO NOT SHIP"))

    def test_plan_rounds_to_whole_weeks_and_rejects_bad_input(self):
        p = plan(0.4, 0.25, 27)
        self.assertEqual(p["days_needed"] % 7, 0)
        with self.assertRaises(ValueError):
            plan(1.2, 0.1, 100)


if __name__ == "__main__":
    unittest.main()
