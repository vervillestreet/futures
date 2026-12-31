import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import analyze, present_value, ramp, rebuild_first_year, yearly

INPUTS = json.loads((ROOT / "data" / "inputs.json").read_text())


class OpenBankingTest(unittest.TestCase):
    def setUp(self):
        self.results = analyze(INPUTS)

    def test_published_lines_add_up(self):
        for column in ("first_year", "final_year", "present_value"):
            parts = sum(b[column] for b in INPUTS["benefits"].values())
            self.assertAlmostEqual(parts, INPUTS["total_benefits"][column], delta=2)

    def test_discounting_reproduces_the_published_total(self):
        published = INPUTS["total_benefits"]["present_value"]
        t = INPUTS["total_benefits"]
        rebuilt = present_value(yearly(t["first_year"], t["final_year"], 10), 0.07)
        self.assertLess(abs(rebuilt / published - 1), 0.001)

    def test_four_of_five_lines_rebuild_within_two_percent(self):
        rebuilt = rebuild_first_year(INPUTS)
        for name, line in INPUTS["benefits"].items():
            ratio = line["first_year"] / rebuilt[name]
            if name == "Small-business bookkeeping":
                self.assertGreater(ratio, 1.28)
            else:
                self.assertLess(abs(ratio - 1), 0.02)

    def test_ramp_reaches_full_use_in_year_eight(self):
        self.assertEqual(ramp([1] * 10, 8)[7:], [1, 1, 1])
        self.assertEqual(ramp([1] * 10, 8)[0], 1 / 8)

    def test_headlines(self):
        self.assertEqual(self.results["small_business_gap_m"], 157)
        self.assertEqual(self.results["annual_cost_over_application_fee"], 36)
        self.assertEqual(self.results["uk_users_share_pct"], 28)

    def test_published_results_match_the_code(self):
        self.assertEqual(json.loads((ROOT / "data" / "results.json").read_text()), self.results)


if __name__ == "__main__":
    unittest.main()
