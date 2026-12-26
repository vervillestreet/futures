from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze  # noqa: E402

CENT = D("0.01")


def cents(value):
    return value.quantize(CENT)


class ReportFigures(unittest.TestCase):
    """Every headline figure in report.md."""

    @classmethod
    def setUpClass(cls):
        cls.r = analyze.analyze()

    def test_general_equipment(self):
        c = self.r["cases"][0]
        self.assertEqual(c["year_one"], D(105000))
        self.assertEqual(cents(c["present_value"]), D("27777.78"))

    def test_other_purchases(self):
        got = [(c["current_first_year"], c["bill_first_year"], c["year_one"], cents(c["present_value"]))
               for c in self.r["cases"][1:]]
        self.assertEqual(got, [(D("0.55"), 1, 67500, D("7936.51")), (1, 1, 0, 0), (1, 1, 0, 0),
                               (D("0.30"), D("0.30"), 0, 0)])

    def test_discount_rates(self):
        self.assertEqual([round(x["present_value"]) for x in self.r["by_discount_rate"]],
                         [0, 16827, 27778, 35156])

    def test_income_limits(self):
        rows = {int(x["income"]): x for x in self.r["by_income"]}
        def pair(income):
            x = rows[income]
            return [round(x[k]["present_value"]) for k in ("losses_carried_forward", "claims_stop_at_income")]
        self.assertEqual(pair(300_000), [15884, 0])
        self.assertEqual(pair(500_000), [22634, 7937])
        self.assertEqual(pair(1_000_000), [27778, 27778])
        for key in ("losses_carried_forward", "claims_stop_at_income"):
            self.assertEqual(rows[500_000][key]["year_one"], 30000)

    def test_published_estimates(self):
        cuts = {x["sector"]: x["points"] for x in self.r["sector_tax_rate_cut"]}
        self.assertEqual(cuts["Transportation and storage"], D("15.6"))
        self.assertEqual(cuts["Construction"], D("5.3"))
        self.assertEqual(min(cuts, key=cuts.get), "Manufacturing and processing")
        self.assertEqual(self.r["budget_cost_five_years"], 36055)
        made = self.r["machinery_2024"]["Manufacturing"]
        self.assertEqual(round(100 * made["parts"]["Processing equipment"] / made["total"]), 69)

    def test_small_business_rate_scales_the_gain(self):
        small = analyze.analyze(tax=D("0.09"))["cases"][0]["present_value"]
        self.assertAlmostEqual(small / self.r["cases"][0]["present_value"], D("0.6"), places=15)

    def test_saved_results_match(self):
        self.assertEqual((analyze.DATA / "results.json").read_text(), analyze.as_json(self.r))


class Model(unittest.TestCase):
    def test_matches_the_closed_form(self):
        for first, rate, discount in ((".3", ".2", ".08"), (".55", ".55", ".12"), ("1", ".2", ".05")):
            f, r, d = D(first), D(rate), D(discount)
            exact = analyze.COST * (f + (1 - f) * r / (r + d)) / (1 + d)
            got = analyze.present_value(analyze.deductions(analyze.COST, f, r), d)
            self.assertAlmostEqual(got, exact, places=6)

    def test_total_tax_is_the_same_under_both_rules(self):
        g = analyze.gain(analyze.COST, D("0.3"), D(1), D("0.2"), D("0.15"), D(0))
        self.assertAlmostEqual(sum(g["by_year"]), D(0), places=6)

    def test_every_dollar_is_deducted_once_when_losses_are_kept(self):
        for income in (100_000, 300_000, 700_000):
            for first in ("0.3", "1"):
                saved = analyze.tax_saved(analyze.COST, D(first), D("0.2"), D(1), D(income), True)
                self.assertAlmostEqual(sum(saved), analyze.COST, places=6)
                self.assertLessEqual(max(saved), income)

    def test_losses_expire(self):
        saved = analyze.tax_saved(analyze.COST, D(1), D("0.2"), D(1), D(10_000), True)
        self.assertEqual(sum(saved), 21 * 10_000)

    def test_dates(self):
        rules = analyze.load("tax-rules.json")
        shares = lambda *a: analyze.first_year_shares(rules, *a)[:2]
        self.assertEqual(shares("8", date(2026, 9, 14), date(2026, 10, 1)), (D("0.3"), D("0.3")))
        self.assertEqual(shares("8", date(2026, 9, 15), date(2026, 10, 1)), (D("0.3"), D(1)))
        with self.assertRaises(ValueError):
            shares("8", date(2026, 10, 1), date(2026, 9, 1))
        with self.assertRaises(ValueError):
            shares("8", date(2026, 10, 1), date(2030, 1, 1))


if __name__ == "__main__":
    unittest.main()
