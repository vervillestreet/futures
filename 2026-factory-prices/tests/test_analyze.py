import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analyze import analyze, fit, load, shift, yearly_change

SOURCES = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))


class FactoryPricesTest(unittest.TestCase):
    def setUp(self):
        self.series = load()
        self.results = analyze(self.series, SOURCES)

    def test_month_arithmetic(self):
        self.assertEqual(shift("2026-11", 2), "2027-01")
        self.assertEqual(shift("2026-01", -1), "2025-12")

    def test_no_month_is_missing(self):
        months = sorted(self.series["cpi_core_goods"])
        self.assertEqual(months, [shift("1999-01", i) for i in range(len(months))])

    def test_published_rates(self):
        # as Statistics Canada reported them for November 2026
        self.assertEqual(self.results["latest"]["producer_prices_ex_energy"], 5.0)
        self.assertEqual(self.results["latest"]["cpi_all_items"], 2.4)

    def test_line_is_recovered_from_made_up_data(self):
        x = {shift("2000-01", i): (i * 7) % 11 for i in range(60)}
        y = {shift(m, 9): 0.5 + 0.3 * v for m, v in x.items()}
        line = fit(x, y, 9)
        self.assertAlmostEqual(line["slope"], 0.3)
        self.assertAlmostEqual(line["intercept"], 0.5)

    def test_pandemic_drives_much_of_the_link(self):
        self.assertLess(self.results["without_pandemic"]["slope"], 0.6 * self.results["all_months"]["slope"])

    def test_split_adds_up(self):
        for row in self.results["split"]:
            self.assertAlmostEqual(row["metals"] + row["rest"], row["total"], delta=0.11)

    def test_yearly_change(self):
        self.assertAlmostEqual(yearly_change({"2020-01": 100, "2021-01": 103})["2021-01"], 3)

    def test_published_results_match_the_code(self):
        self.assertEqual(json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8")), self.results)


if __name__ == "__main__":
    unittest.main()
