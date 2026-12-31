import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import FORMATS, analyze, load, window

ROWS = load()


class RestaurantTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = analyze(ROWS)

    def test_every_month_is_present_once(self):
        months = [r["month"] for r in ROWS]
        self.assertEqual(months, [f"{y}-{m:02}" for y in range(2001, 2027) for m in range(1, 13)][:len(months)])
        self.assertEqual(months[-1], "2026-10")

    def test_formats_add_up_to_the_total(self):
        for r in ROWS:
            if all(r[f] is not None for f in FORMATS):
                self.assertLessEqual(abs(r["total"] - sum(r[f] for f in FORMATS[1:])), 2, r["month"])

    def test_the_only_gap_is_full_service_in_december_2021(self):
        self.assertEqual([(r["month"], f) for r in ROWS for f in FORMATS if r[f] is None], [("2021-12", "full_service")])

    def test_since_2001(self):
        s = self.r["since_2001"]
        self.assertEqual((s["menu_prices_pct"], s["population_pct"]), (124.2, 22.6))
        self.assertEqual([s["formats"][f]["after_prices_per_person_pct"] for f in FORMATS], [0.1, -11.9, 41.5, 2.5, -62.9])

    def test_since_2019(self):
        s = self.r["since_2019"]
        self.assertEqual((s["formats"]["total"]["sales_pct"], s["menu_prices_pct"], s["formats"]["total"]["after_prices_per_person_pct"]), (36.6, 37.3, -7.2))

    def test_price_volume_and_people_multiply_back_to_sales(self):
        for part in ("since_2001", "since_2019", "last_year"):
            s = self.r[part]
            t = s["formats"]["total"]
            product = (1 + s["menu_prices_pct"] / 100) * (1 + s["population_pct"] / 100) * (1 + t["after_prices_per_person_pct"] / 100)
            self.assertAlmostEqual(product, 1 + t["sales_pct"] / 100, delta=0.005)

    def test_best_summer_since_2022(self):
        q = {y: v["after_prices_pct"] for y, v in self.r["third_quarter_change_from_a_year_earlier"].items()}
        self.assertEqual((q["2026"], q["2022"]), (2.7, 6.1))
        self.assertEqual(max(q[y] for y in ("2023", "2024", "2025", "2026")), q["2026"])

    def test_window_is_twelve_months(self):
        self.assertEqual([len(window(ROWS, "2001-12")), window(ROWS, "2026-10")[0]["month"]], [12, "2025-11"])

    def test_published_results_match_the_code(self):
        self.assertEqual(json.loads((ROOT / "data" / "results.json").read_text()), self.r)


if __name__ == "__main__":
    unittest.main()
