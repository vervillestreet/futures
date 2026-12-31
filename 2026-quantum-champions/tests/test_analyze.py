import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import analyze

INPUTS = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))


class QuantumTest(unittest.TestCase):
    def setUp(self):
        self.results = analyze(INPUTS)

    def test_phase_one_adds_up(self):
        canada = INPUTS["canada_cad_m"]
        self.assertEqual(canada["phase_one_per_company"] * canada["companies"], canada["phase_one_total"])

    def test_average_share_of_phase_two(self):
        self.assertEqual(self.results["phase_two_average_per_company_cad_m"], 50.0)

    def test_final_american_stage_against_the_canadian_average(self):
        self.assertEqual(self.results["stage_c_cad_m"], 431)
        self.assertEqual(self.results["stage_c_to_phase_two"], 8.6)

    def test_first_australian_award_already_beats_the_average(self):
        self.assertGreater(self.results["diraq_first_award_cad_m"], self.results["phase_two_average_per_company_cad_m"])

    def test_published_results_match_the_code(self):
        self.assertEqual(json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8")), self.results)


if __name__ == "__main__":
    unittest.main()
