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

    def test_price(self):
        self.assertEqual(self.r["enterprise_value"], 863.9)
        self.assertEqual(self.r["multiples_at_offer"], {"revenue": 4.2, "recurring": 8.8, "ebitda": 32.4})
        self.assertEqual(self.r["multiples_before"], {"revenue": 2.6, "recurring": 5.5, "ebitda": 20.3})

    def test_premium_and_gap(self):
        self.assertEqual([round(100 * self.r[k]) for k in ("premium_to_december_14", "premium_to_december_3", "gap_to_offer")], [56, 40, 1])

    def test_october_quarter(self):
        self.assertEqual(self.r["october_quarter"], {"growth": 0.151, "growth_without_hardware": 0.052, "hardware_share_of_growth": 0.68})

    def test_comparable_deals(self):
        self.assertEqual(self.r["comparable_deals"], {
            "Couchbase": {"revenue": None, "recurring": 5.4, "ebitda": None},
            "Copperleaf": {"revenue": 10.2, "recurring": 13.5, "ebitda": None},
            "Logility": {"revenue": 3.8, "recurring": None, "ebitda": 25.2},
            "E2open": {"revenue": 3.5, "recurring": None, "ebitda": 9.7}})

    def test_margin_table(self):
        rows = [[round(100 * v) for v in row["by_growth"].values()] for row in self.r["margin_needed"]]
        self.assertEqual(rows, [[40, 33, 29], [30, 25, 22], [24, 20, 18], [50, 41, 36], [37, 31, 27], [30, 25, 22]])
        self.assertEqual(self.r["value_needed"], {"0.15": 1804, "0.20": 2232})
        self.assertEqual(self.r["trailing_margin"], 0.13)

    def test_lines_add_up_to_the_change_in_revenue(self):
        q = DATA["october_quarter"]
        self.assertAlmostEqual(sum(float(v) for v in q["change_by_line"].values()),
                               float(q["revenue"]) - float(q["revenue_year_earlier"]), places=3)

    def test_saved_results_are_current(self):
        self.assertEqual(json.loads(analyze.RESULTS.read_text()), analyze.analyze(DATA))


if __name__ == "__main__":
    unittest.main()
