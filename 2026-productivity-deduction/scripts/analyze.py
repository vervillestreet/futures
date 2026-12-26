"""What immediate expensing is worth to the firm that buys the equipment.

Compares the deductions on one purchase under current law and under Bill C-43.
Reads data/*.json and writes data/results.json. Standard library only.

    python scripts/analyze.py
    python scripts/analyze.py --tax 0.265 --discount 0.10
"""
from argparse import ArgumentParser
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
COST = D(1_000_000)
YEARS = 200          # long enough for a declining balance to run out
CARRY_FORWARD = 20   # years a non-capital loss stays usable


def load(name):
    return json.loads((DATA / name).read_text())


def first_year_shares(rules, asset_class, acquired, in_use):
    """First-year deduction under current law and under the bill, plus the rate after that."""
    if in_use < acquired:
        raise ValueError("Equipment cannot be in use before it is bought")
    if acquired.year != 2026 or in_use.year > 2029:
        raise ValueError("The rules here cover 2026 purchases in use by 2029")
    rule = rules["classes"][asset_class]
    current = D(rule["first_year"]["before_2027" if in_use.year < 2027 else "2027_to_2029"])
    start = date.fromisoformat(rules["proposal_applies_to_property_acquired_on_or_after"])
    return current, (D(1) if acquired >= start else current), D(rule["rate"])


def deductions(cost, first, rate, years=YEARS):
    """Deductions by year when the firm always claims the maximum."""
    left, out = cost, []
    for year in range(years):
        claim = left * (first if year == 0 else rate)
        out.append(claim)
        left -= claim
    return out


def present_value(amounts, discount):
    """Value today of year-end amounts, the first one a year away."""
    return sum(a / (1 + discount) ** (n + 1) for n, a in enumerate(amounts))


def gain(cost, current, proposed, rate, tax, discount):
    """Tax saved in year one, and the value today of the change in timing."""
    a, b = deductions(cost, current, rate), deductions(cost, proposed, rate)
    diff = [tax * (y - x) for x, y in zip(a, b)]
    return {"year_one": diff[0], "present_value": present_value(diff, discount), "by_year": diff}


def tax_saved(cost, first, rate, tax, income, keep_losses):
    """Tax saved each year by a firm with steady taxable income before the deduction.

    keep_losses=False  claims stop at that year's income; the rest stays in the pool
    keep_losses=True   the full claim is made and any loss is used in later years
    """
    left, losses, saved = cost, [], []
    for year in range(YEARS):
        maximum = left * (first if year == 0 else rate)
        claim = maximum if keep_losses else min(maximum, income)
        left -= claim
        used = min(claim, income)
        if claim > used:
            losses.append([year, claim - used])
        room = income - used
        losses = [x for x in losses if year - x[0] <= CARRY_FORWARD]
        for loss in losses:                      # oldest first
            take = min(room, loss[1])
            loss[1] -= take
            room -= take
            used += take
        losses = [x for x in losses if x[1] > 0]
        saved.append(tax * used)
    return saved


def by_income(current, proposed, rate, tax, discount, incomes):
    rows = []
    for income in incomes:
        row = {"income": income}
        for name, keep in (("claims_stop_at_income", False), ("losses_carried_forward", True)):
            a = tax_saved(COST, current, rate, tax, income, keep)
            b = tax_saved(COST, proposed, rate, tax, income, keep)
            row[name] = {"year_one": b[0] - a[0],
                         "present_value": present_value([y - x for x, y in zip(a, b)], discount)}
        rows.append(row)
    return rows


CASES = [
    ("General equipment, bought and in use Oct 2026", "8", date(2026, 10, 1), date(2026, 10, 1)),
    ("Computers in use in 2027", "50", date(2026, 10, 1), date(2027, 1, 1)),
    ("Computers in use by Dec 2026", "50", date(2026, 10, 1), date(2026, 12, 31)),
    ("Manufacturing machinery in use in 2027", "43", date(2026, 10, 1), date(2027, 1, 1)),
    ("General equipment bought before Sept 15, 2026", "8", date(2026, 9, 14), date(2026, 10, 1)),
]


def analyze(tax=D("0.15"), discount=D("0.08")):
    rules = load("tax-rules.json")
    cases = []
    for label, asset_class, acquired, in_use in CASES:
        now, bill, rate = first_year_shares(rules, asset_class, acquired, in_use)
        g = gain(COST, now, bill, rate, tax, discount)
        cases.append({"case": label, "class": asset_class, "current_first_year": now,
                      "bill_first_year": bill, "year_one": g["year_one"],
                      "present_value": g["present_value"], "by_year": g["by_year"][:15]})
    now, bill, rate = first_year_shares(rules, "8", *CASES[0][2:])
    machinery = load("machinery-2024.json")["industries"]
    exposure = {}
    for industry, rows in machinery.items():
        total = D(rows["Total machinery and equipment"]["value"])
        parts = {k: D(v["value"]) for k, v in rows.items()
                 if v["value"] is not None and not k.startswith("Total")}
        if sum(parts.values()) > total:
            raise ValueError(f"Categories exceed the total in {industry}")
        exposure[industry] = {"total": total, "parts": parts,
                              "not_shown": total - sum(parts.values())}
    cost = [D(x) for x in load("budget-cost.json")["productivity_mega_deduction"]]
    return {
        "assumptions": {"purchase": COST, "federal_tax_rate": tax, "discount_rate": discount},
        "cases": cases,
        "by_discount_rate": [{"discount_rate": d, "present_value":
                              gain(COST, now, bill, rate, tax, d)["present_value"]}
                             for d in (D("0"), D("0.04"), D("0.08"), D("0.12"))],
        "by_income": by_income(now, bill, rate, tax, discount,
                               [D(n) * 50_000 for n in range(2, 25)]),
        "machinery_2024": exposure,
        "budget_cost_five_years": sum(cost),
        "sector_tax_rate_cut": [{"sector": r["sector"], "points": D(r["before"]) - D(r["after"])}
                                for r in load("sector-tax-rates.json")["sectors"]],
    }


def as_json(results):
    def number(value):
        if isinstance(value, D):
            return format(value.quantize(D("0.01") if abs(value) >= 1000 else D("0.0001")).normalize(), "f")
        raise TypeError(type(value))
    return json.dumps(results, indent=1, default=number) + "\n"


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tax", type=D, default=D("0.15"))
    parser.add_argument("--discount", type=D, default=D("0.08"))
    args = parser.parse_args()
    if not (0 <= args.tax <= 1 and 0 <= args.discount <= 1):
        parser.error("Rates must be between 0 and 1")
    results = as_json(analyze(args.tax, args.discount))
    if (args.tax, args.discount) == (D("0.15"), D("0.08")):
        (DATA / "results.json").write_text(results)
        print("wrote data/results.json")
    else:
        print(results, end="")
