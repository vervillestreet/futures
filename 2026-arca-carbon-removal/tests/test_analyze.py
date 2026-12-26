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
        p = self.r["price"]
        self.assertEqual((p["usd"], p["cad"], p["above_average"], p["other_contracts"]), (492, 707, 0.28, 18))
        self.assertEqual(list(p["by_seller"])[:5], ["Heirloom", "Phlair", "280 Earth", "44.01", "Arca"])

    def test_value_today(self):
        self.assertEqual(self.r["value_today"], {"0.08": 43, "0.10": 37, "0.15": 25})
        self.assertEqual(self.r["revenue_a_year"], 9.3)

    def test_plant(self):
        self.assertEqual(self.r["share_of_plant_sold"], 0.79)

    def test_delivery(self):
        d = self.r["delivery"]
        self.assertEqual((d["sellers"], d["contracted"], d["delivered"], d["share"]), (17, 1983277, 95710, 0.048))
        self.assertEqual((d["largest"], d["largest_share"], d["share_without_largest"]), ("Vaulted Deep", 0.72, 0.015))
        self.assertEqual(self.r["no_longer_listed"], {"sellers": ["Heirloom", "CarbonCapture Inc."], "usd_millions": 46.6, "tonnes": 72400})

    def test_other_buyers(self):
        self.assertEqual(self.r["rest_of_sales"], {"frontier_cad_millions": 121, "usd_a_tonne_if_all_microsoft": 416})
        self.assertEqual(self.r["federal_commitment"], {"tonnes": 14140, "months_of_output": 7.1})

    def test_saved_results_are_current(self):
        self.assertEqual(json.loads(analyze.RESULTS.read_text()), analyze.analyze(DATA))


if __name__ == "__main__":
    unittest.main()
