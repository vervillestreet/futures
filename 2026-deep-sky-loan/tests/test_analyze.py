import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import analyze, credit, interest, own_cash, spending_for

INPUTS = json.loads((ROOT / "data" / "inputs.json").read_text())


class DeepSkyTest(unittest.TestCase):
    def setUp(self):
        self.results = analyze(INPUTS)

    def test_ceiling_on_the_reported_project_cost(self):
        self.assertEqual(self.results["credit_ceiling_on_project_cad_m"],
                         {"full_rate": 34.8, "without_labour_conditions": 29.0})

    def test_spending_and_credit_are_inverse(self):
        self.assertAlmostEqual(credit(spending_for(10, 0.6), 0.6), 10)
        self.assertEqual(self.results["spending_behind_10m_of_credit_cad_m"]["full_rate"], 16.7)

    def test_labour_conditions_cost_a_sixth_of_the_credit(self):
        self.assertEqual(self.results["share_of_credit_lost_without_labour_conditions_pct"], 16.7)

    def test_wait_costs_less_than_the_labour_conditions(self):
        self.assertAlmostEqual(interest(10, 0.0495, 18), 0.7425)
        self.assertLess(self.results["interest_share_of_credit_pct"],
                        self.results["share_of_credit_lost_without_labour_conditions_pct"] / 2)

    def test_own_cash(self):
        self.assertAlmostEqual(own_cash(0.6, 0.8), 52)
        self.assertAlmostEqual(own_cash(0.6, 1.0), 40)
        self.assertAlmostEqual(own_cash(0.6, 0.0), 100)

    def test_published_results_match_the_code(self):
        self.assertEqual(json.loads((ROOT / "data" / "results.json").read_text()), self.results)


if __name__ == "__main__":
    unittest.main()
