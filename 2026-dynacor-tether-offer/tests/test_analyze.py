import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import analyze, largest_holding_below, others_needed, share_accepted

INPUTS = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))


class DynacorTest(unittest.TestCase):
    def setUp(self):
        self.results = analyze(INPUTS)

    def test_every_version_of_the_offer_stops_at_the_same_holding(self):
        self.assertEqual(set(self.results["offer_plus_holding"]), {self.results["largest_holding_below_20pct"]})

    def test_one_more_share_would_reach_the_limit(self):
        cap, shares = self.results["largest_holding_below_20pct"], INPUTS["shares_outstanding"]["value"]
        self.assertLess(cap / shares, 0.20)
        self.assertGreaterEqual((cap + 1) / shares, 0.20)
        self.assertEqual(largest_holding_below(0.20, 100), 19)

    def test_pro_rata(self):
        self.assertEqual(share_accepted(100, 200), 1.0)
        self.assertEqual(share_accepted(400, 100), 0.25)

    def test_majority(self):
        self.assertAlmostEqual(others_needed(100, 40), 11 / 60)

    def test_block_on_two_thirds_votes(self):
        self.assertGreater(self.results["vote_share_at_june_turnout_pct"]["at_cap"], 100 / 3)
        self.assertLess(self.results["june_turnout_pct"], self.results["turnout_below_which_cap_blocks_two_thirds_pct"])

    def test_published_results_match_the_code(self):
        self.assertEqual(json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8")), self.results)


if __name__ == "__main__":
    unittest.main()
