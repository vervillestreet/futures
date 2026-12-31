import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import analyze, waterfall

INPUTS = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))


class UniUniTest(unittest.TestCase):
    def setUp(self):
        self.results = analyze(INPUTS)

    def test_book_assets_add_up_to_the_receivers_total(self):
        self.assertEqual(self.results["book_assets_usd_m"], 117.7)

    def test_bank_loan_matches_the_claim_gofo_now_holds(self):
        self.assertAlmostEqual(self.results["bank_loan_usd_m"], self.results["gofo_secured_usd_m"], delta=0.15)

    def test_waterfall_order(self):
        self.assertEqual(waterfall(3, 5, 31, 42), (0.0, 0.0))
        self.assertEqual(waterfall(20, 5, 31, 42), (15, 0.0))
        self.assertEqual(waterfall(50, 5, 31, 42), (31, 14))
        self.assertEqual(waterfall(500, 5, 31, 42), (31, 42))

    def test_break_even_points(self):
        self.assertEqual(self.results["share_of_book_that_repays_secured_pct"], 31)
        self.assertEqual(self.results["share_of_book_that_repays_everyone_pct"], 66)

    def test_recovery_never_falls_as_proceeds_rise(self):
        cents = [c["unsecured_cents"] for c in self.results["recovery"]]
        self.assertEqual(cents, sorted(cents))

    def test_published_results_match_the_code(self):
        self.assertEqual(json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8")), self.results)


if __name__ == "__main__":
    unittest.main()
