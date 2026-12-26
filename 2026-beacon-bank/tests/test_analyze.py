from datetime import date
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze  # noqa: E402

DATA = json.loads(analyze.DATA.read_text())


class ReportFigures(unittest.TestCase):
    """The dates in report.md."""

    @classmethod
    def setUpClass(cls):
        cls.r = analyze.analyze(DATA)

    def test_dates(self):
        self.assertEqual([self.r[k] for k in ("last_notice", "objections_close", "phase_2_ends", "earliest_opening")],
                         ["2027-01-09", "2027-02-08", "2028-01-09", "2028-04-09"])

    def test_months(self):
        self.assertAlmostEqual(self.r["months_from_framework"], 22, delta=0.5)  # "about 22 months"
        self.assertAlmostEqual(self.r["months_from_report"], 16, delta=0.6)
        self.assertGreater(self.r["questrade_last_stage_months"], 7)

    def test_months_carry_over_the_year(self):
        self.assertEqual(analyze.add_months(date(2026, 11, 9), 3), date(2027, 2, 9))

    def test_saved_results_are_current(self):
        self.assertEqual(json.loads(analyze.RESULTS.read_text()), analyze.analyze(DATA))


if __name__ == "__main__":
    unittest.main()
