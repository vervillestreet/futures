import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze  # noqa: E402

DATA = json.loads(analyze.DATA.read_text())


class ReportFigures(unittest.TestCase):
    """The headline figures in report.md."""

    @classmethod
    def setUpClass(cls):
        cls.r = analyze.analyze(DATA)

    def test_credit(self):
        self.assertEqual(self.r["credit"]["manufacturing"], {"Montréal": 13125, "highest region": 21875})
        self.assertEqual(self.r["credit"]["computers"]["Montréal"], 14250)

    def test_write_off_adds_nothing_for_machines_and_about_610_for_computers(self):
        self.assertEqual(self.r["write_off_gain"], {"manufacturing": 0, "computers": 608})

    def test_five_year_totals(self):
        self.assertEqual(self.r["five_years"], {"tax_relief": 4562.6, "subsidy_cuts": 1753.3, "difference": 2809.3})

    def test_bridge_is_15_percent_of_one_year(self):
        self.assertEqual(round(self.r["bridge"]["strategy_a_year"]), 593)
        self.assertEqual(round(100 * self.r["bridge"]["share_of_one_year"]), 15)


class Method(unittest.TestCase):
    def test_a_full_first_year_deduction_is_worth_one_year_of_discounting(self):
        self.assertAlmostEqual(analyze.present_value_of_deductions(1.0, 1.0, 0.08), 1 / 1.08)

    def test_slower_deductions_are_worth_less(self):
        self.assertLess(analyze.present_value_of_deductions(0.3, 0.2, 0.08), analyze.present_value_of_deductions(0.55, 0.55, 0.08))

    def test_the_whole_cost_is_deducted(self):
        self.assertAlmostEqual(analyze.present_value_of_deductions(0.55, 0.55, 0.0), 1.0)

    def test_saved_results_are_current(self):
        self.assertEqual(json.loads(analyze.RESULTS.read_text()), analyze.analyze(DATA))


if __name__ == "__main__":
    unittest.main()
