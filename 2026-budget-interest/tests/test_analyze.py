from copy import deepcopy
from decimal import Decimal as D
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze  # noqa: E402

DATA = json.loads(analyze.DATA.read_text())


class ReportFigures(unittest.TestCase):
    """Every headline figure in report.md."""

    @classmethod
    def setUpClass(cls):
        cls.r = analyze.analyze(DATA)

    def test_interest_is_more_than_the_whole_rise_in_the_underlying_deficit(self):
        c = self.r["changes"][0]
        self.assertEqual((c["start"], c["end"]), ("2025-26", "2030-31"))
        self.assertEqual(c["from"]["underlying"], D("-25.6"))
        self.assertEqual(c["to"]["underlying"], D("-56.6"))
        self.assertEqual(c["change"], {
            "balance": D("-13.6"), "interest": D("32.0"), "primary": D("18.4"),
            "underlying": D("-31.0"), "core": D("1.0"),
            "interest_as_share_of_primary_gain": D("32.0") / D("18.4")})

    def test_later_starting_years(self):
        a, b = (c["change"] for c in self.r["changes"][1:])
        self.assertEqual([a[k] for k in ("primary", "interest", "balance", "underlying")],
                         [D("34.7"), D("25.3"), D("9.4"), D("6.0")])
        self.assertEqual([b[k] for k in ("primary", "interest", "balance", "underlying")],
                         [D("27.8"), D("18.2"), D("9.6"), D("5.8")])
        self.assertEqual(round(100 * a["interest_as_share_of_primary_gain"]), 73)
        self.assertEqual(round(100 * b["interest_as_share_of_primary_gain"]), 65)

    def test_interest_share_of_revenue(self):
        s = self.r["share_of_revenue"]
        cents = {p["year"]: 100 * p["share"] for p in s["series"]}
        self.assertEqual((s["peak"]["year"], s["low"]["year"]), ("1990-91", "2021-22"))
        self.assertEqual([round(cents[y], 1) for y in ("1990-91", "2021-22", "2025-26", "2030-31")],
                         [D("37.6"), D("5.9"), D("10.2"), D("13.6")])
        self.assertEqual(round(100 * s["share_of_fall_reversed"]), 24)
        higher = [y for y, v in cents.items() if v > cents["2030-31"]]
        self.assertEqual(max(higher), "2006-07")

    def test_growth(self):
        g = self.r["growth"]
        self.assertEqual(g["lines"][0]["line"], "Public debt charges")
        self.assertEqual(round(100 * g["lines"][0]["annual_growth"], 1), D("9.2"))
        self.assertEqual(round(100 * g["revenue"], 1), D("3.9"))

    def test_operating_balance_without_forgone_tax(self):
        o = self.r["operating"]
        self.assertEqual(o["first_surplus"], {"reported": "2027-28", "without_add_back": "2028-29"})
        rows = {x["year"]: x["without_add_back"] for x in o["years"]}
        self.assertEqual((rows["2027-28"], rows["2028-29"]), (D("-5.6"), D("3.3")))

    def test_the_split_of_the_interest_share_adds_up(self):
        parts = self.r["why_share_rises"]
        c = self.r["changes"][1]
        rise = c["to"]["interest_share"] - c["from"]["interest_share"]
        self.assertAlmostEqual(parts["from_interest"] + parts["from_revenue"], rise, places=20)

    def test_saved_results_match(self):
        self.assertEqual(analyze.RESULTS.read_text(), analyze.as_json(self.r))


class BadInputs(unittest.TestCase):
    def test_a_table_that_does_not_add_up_is_refused(self):
        for table, key in (("summary", "interest"), ("operating", "day_to_day_expenses")):
            data = deepcopy(DATA)
            data[table][-1][key] = str(D(data[table][-1][key]) + 3)
            with self.subTest(table=table), self.assertRaisesRegex(ValueError, "does not add up"):
                analyze.analyze(data)

    def test_a_repeated_year_is_refused(self):
        data = deepcopy(DATA)
        data["summary"].append(data["summary"][-1])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            analyze.analyze(data)

    def test_history_agrees_with_the_budget_in_the_shared_year(self):
        history = {r["year"]: r for r in DATA["history"]}["2025-26"]
        budget = DATA["summary"][0]
        for key in ("revenue", "interest"):
            self.assertEqual(round(D(history[key]), 1), D(budget[key]))


if __name__ == "__main__":
    unittest.main()
