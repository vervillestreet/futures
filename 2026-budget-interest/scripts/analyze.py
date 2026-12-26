"""Work out how much of the change in Ottawa's deficit is interest.

Reads data/budget-2026.json and writes data/results.json. Standard library only.

    python scripts/analyze.py
"""
from decimal import Decimal as D
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "budget-2026.json"
RESULTS = ROOT / "data" / "results.json"

# The published table is rounded to CAD 0.1 billion, so sums can miss by this much.
ROUNDING = D("0.15")


def check(data):
    """Stop if the published tables do not add up."""
    years = [row["year"] for row in data["summary"]]
    if len(set(years)) != len(years):
        raise ValueError("Duplicate fiscal year")
    for row in data["summary"]:
        balance = (D(row["revenue"]) - D(row["program_expenses"])
                   - D(row["interest"]) - D(row["actuarial_losses"]))
        if abs(balance - D(row["balance"])) > ROUNDING:
            raise ValueError(f"Balance does not add up in {row['year']}")
    revenue = {row["year"]: D(row["revenue"]) for row in data["summary"]}
    for row in data["operating"]:
        balance = (revenue[row["year"]] + D(row["forgone_tax_revenue_added_back"])
                   - D(row["day_to_day_expenses"]))
        if abs(balance - D(row["reported_operating_balance"])) > ROUNDING:
            raise ValueError(f"Operating balance does not add up in {row['year']}")


def levels(row):
    """The balances used in the report, CAD billions.

    primary     balance before interest
    underlying  balance before net actuarial gains and losses
    core        balance before both: revenue less program expenses
    """
    revenue, program, interest, balance = (
        D(row[k]) for k in ("revenue", "program_expenses", "interest", "balance"))
    core = revenue - program
    return {"balance": balance, "interest": interest, "primary": balance + interest,
            "underlying": core - interest, "core": core, "interest_share": interest / revenue}


def change(data, start, end):
    rows = {row["year"]: levels(row) for row in data["summary"]}
    first, last = rows[start], rows[end]
    out = {k: last[k] - first[k] for k in ("balance", "interest", "primary", "underlying", "core")}
    out["interest_as_share_of_primary_gain"] = (
        out["interest"] / out["primary"] if out["primary"] > 0 else None)
    return {"start": start, "end": end, "from": first, "to": last, "change": out}


def share_of_revenue(data):
    """Interest per dollar of revenue: actuals, then the Budget forecast."""
    series = [{"year": r["year"], "kind": "actual", "share": D(r["interest"]) / D(r["revenue"])}
              for r in data["history"]]
    done = {r["year"] for r in series}
    series += [{"year": r["year"], "kind": "forecast", "share": D(r["interest"]) / D(r["revenue"])}
               for r in data["summary"] if r["year"] not in done]
    actual = [r for r in series if r["kind"] == "actual"]
    peak = max(actual, key=lambda r: r["share"])
    low = min((r for r in actual if r["year"] > peak["year"]), key=lambda r: r["share"])
    end = series[-1]
    return {"series": series, "peak": peak, "low": low, "end": end,
            "share_of_fall_reversed": (end["share"] - low["share"]) / (peak["share"] - low["share"])}


def why_share_rises(data, start, end):
    """Split the rise in interest/revenue between more interest and more revenue.

    Averages the two orders of substitution, so neither variable goes first.
    """
    rows = {r["year"]: r for r in data["summary"]}
    i0, i1 = D(rows[start]["interest"]), D(rows[end]["interest"])
    r0, r1 = D(rows[start]["revenue"]), D(rows[end]["revenue"])
    return {"from_interest": (i1 - i0) * (1 / r0 + 1 / r1) / 2,
            "from_revenue": (i0 + i1) * (1 / r1 - 1 / r0) / 2}


def growth(data):
    """Average annual growth of each spending line, 2026-27 to 2030-31."""
    rows = [{"line": k, "start": D(a), "end": D(b), "annual_growth": (D(b) / D(a)) ** (D(1) / 4) - 1}
            for k, (a, b) in data["programs_2026_27_to_2030_31"].items()]
    first, last = data["summary"][1], data["summary"][-1]
    revenue = (D(last["revenue"]) / D(first["revenue"])) ** (D(1) / 4) - 1
    return {"revenue": revenue, "lines": sorted(rows, key=lambda r: -r["annual_growth"])}


def operating(data):
    """The operating balance as reported, and without the forgone-tax add-back."""
    revenue = {r["year"]: D(r["revenue"]) for r in data["summary"]}
    rows = [{"year": r["year"], "reported": D(r["reported_operating_balance"]),
             "added_back": D(r["forgone_tax_revenue_added_back"]),
             "without_add_back": revenue[r["year"]] - D(r["day_to_day_expenses"])}
            for r in data["operating"]]
    first = {k: next(r["year"] for r in rows if r[k] > 0) for k in ("reported", "without_add_back")}
    return {"years": rows, "first_surplus": first}


def analyze(data):
    check(data)
    end = data["summary"][-1]["year"]
    return {
        "unit": data["unit"],
        "changes": [change(data, start, end) for start in ("2025-26", "2026-27", "2027-28")],
        "share_of_revenue": share_of_revenue(data),
        "why_share_rises": why_share_rises(data, "2026-27", end),
        "growth": growth(data),
        "operating": operating(data),
        "rate_shock_100bp": data["rate_shock_100bp"],
    }


def as_json(results):
    def number(value):
        if isinstance(value, D):
            return format(value.quantize(D("0.000001")).normalize(), "f")
        raise TypeError(type(value))
    return json.dumps(results, indent=1, default=number) + "\n"


if __name__ == "__main__":
    RESULTS.write_text(as_json(analyze(json.loads(DATA.read_text()))))
    print(f"wrote {RESULTS.relative_to(ROOT)}")
