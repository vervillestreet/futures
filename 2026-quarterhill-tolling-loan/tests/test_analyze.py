import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import analyze, ebitda_needed, total

INPUTS = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))


class QuarterhillTest(unittest.TestCase):
    def setUp(self):
        self.results = analyze(INPUTS)

    def test_four_quarters_are_added(self):
        self.assertEqual(len(INPUTS["adjusted_ebitda_usd_m"]) - 1, 4)
        self.assertAlmostEqual(total(INPUTS["adjusted_ebitda_usd_m"]), 14.94)

    def test_loan_is_larger_than_the_cash_price(self):
        self.assertGreater(INPUTS["debt_usd_m"]["new_term_loan"], INPUTS["price_usd_m"]["cash"])

    def test_todays_earnings_do_not_carry_the_debt(self):
        self.assertEqual(self.results["debt_to_trailing_ebitda"], 7.1)
        self.assertGreater(self.results["gap_to_limit_usd_m"]["with_cash"], 0)

    def test_needed_earnings_meet_the_limit_exactly(self):
        self.assertAlmostEqual(105.4 / ebitda_needed(105.4, 4.25), 4.25)

    def test_debt_fits_well_below_the_target_margin(self):
        self.assertEqual(self.results["combined_margin_that_meets_limit_pct"], {"with_cash": 5.0, "without_cash": 6.2})

    def test_target_covers_the_debt(self):
        self.assertLess(self.results["debt_to_target_ebitda"]["low"], INPUTS["leverage_limit"]["value"])

    def test_published_results_match_the_code(self):
        self.assertEqual(json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8")), self.results)


if __name__ == "__main__":
    unittest.main()
