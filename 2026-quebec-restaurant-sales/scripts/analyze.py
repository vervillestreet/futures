"""Québec restaurant sales since 2001, after menu prices and population.

Reads data/quebec-monthly.csv and writes data/results.json. Standard library only.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORMATS = ("total", "full_service", "limited_service", "special", "drinking_places")


def load(path=ROOT / "data" / "quebec-monthly.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: (v if k == "month" else float(v) if v else None) for k, v in row.items()} for row in csv.DictReader(f)]


def window(rows, end):
    """The 12 months ending in a given month."""
    last = next(i for i, r in enumerate(rows) if r["month"] == end)
    if last < 11:
        raise ValueError("Fewer than 12 months of data")
    return rows[last - 11:last + 1]


def year_ending(rows, end, price="restaurant_price_index"):
    """Sales, sales at 2002 menu prices and average population over 12 months. Sales are C$ thousands."""
    w = window(rows, end)
    out = {"population": sum(r["population"] for r in w) / 12, "all_items": sum(r["all_items_index"] for r in w) / 12,
           "alcohol": sum(r["alcohol_served_index"] for r in w) / 12, "sales": {}, "real": {}}
    for f in FORMATS:
        complete = all(r[f] is not None for r in w)
        out["sales"][f] = sum(r[f] for r in w) if complete else None
        out["real"][f] = sum(100 * r[f] / r[price] for r in w) if complete else None
    return out


def pct(new, old):
    return 100 * (new / old - 1)


def compare(rows, start, end):
    a, b = year_ending(rows, start), year_ending(rows, end)
    people = b["population"] / a["population"]
    return {
        "menu_prices_pct": round(pct(b["sales"]["total"] / b["real"]["total"], a["sales"]["total"] / a["real"]["total"]), 1),
        "all_consumer_prices_pct": round(pct(b["all_items"], a["all_items"]), 1),
        "population_pct": round(100 * (people - 1), 1),
        "formats": {f: {"sales_pct": round(pct(b["sales"][f], a["sales"][f]), 1),
                        "after_prices_pct": round(pct(b["real"][f], a["real"][f]), 1),
                        "after_prices_per_person_pct": round(pct(b["real"][f] / people, a["real"][f]), 1),
                        "share_start_pct": round(100 * a["sales"][f] / a["sales"]["total"], 1),
                        "share_end_pct": round(100 * b["sales"][f] / b["sales"]["total"], 1)} for f in FORMATS},
    }


def full_service_with_drinks(rows, end, drinks_share):
    """Full-service change per person when part of its sales is priced with the index for drinks in bars."""
    a, b = year_ending(rows, "2001-12"), year_ending(rows, end)
    food = (b["sales"]["total"] / b["real"]["total"]) / (a["sales"]["total"] / a["real"]["total"])
    price = (1 - drinks_share) * food + drinks_share * b["alcohol"] / a["alcohol"]
    return pct(b["sales"]["full_service"] / a["sales"]["full_service"] / price / (b["population"] / a["population"]), 1)


def quarter(rows, year, first_month):
    months = [f"{year}-{m:02}" for m in range(first_month, first_month + 3)]
    w = [r for r in rows if r["month"] in months]
    return sum(r["total"] for r in w), sum(r["total"] / r["restaurant_price_index"] for r in w)


def index_series(rows, base="2001-12"):
    """Sales per person at constant menu prices, 12-month windows, 2001 = 100."""
    b = year_ending(rows, base)
    out = []
    for r in rows[11:]:
        y = year_ending(rows, r["month"])
        out.append({"month": r["month"], **{f: None if y["real"][f] is None else
                    round(100 * (y["real"][f] / y["population"]) / (b["real"][f] / b["population"]), 1) for f in FORMATS}})
    return out


def analyze(rows, last="2026-10"):
    now = year_ending(rows, last)
    then = year_ending(rows, "2001-12")
    series = index_series(rows)
    peak = max(series, key=lambda s: s["total"])
    summers = {y: quarter(rows, y, 7) for y in range(2021, 2027)}
    bars = now["sales"]["drinking_places"] / now["alcohol"] / now["population"] / (then["sales"]["drinking_places"] / then["alcohol"] / then["population"])
    return {
        "last_month": last,
        "sales_last_12_months_cad_bn": {f: round(now["sales"][f] / 1e6, 2) for f in FORMATS},
        "sales_per_person_cad": {"2001": round(1000 * then["sales"]["total"] / then["population"]),
                                 "last_12_months": round(1000 * now["sales"]["total"] / now["population"])},
        "since_2001": compare(rows, "2001-12", last),
        "since_2019": compare(rows, "2019-10", last),
        "last_year": compare(rows, "2025-10", last),
        "third_quarter_change_from_a_year_earlier": {
            str(y): {"sales_pct": round(pct(summers[y][0], summers[y - 1][0]), 1),
                     "after_prices_pct": round(pct(summers[y][1], summers[y - 1][1]), 1)} for y in range(2022, 2027)},
        "full_service_per_person_if_drinks_are_a_fifth_of_sales_pct": round(full_service_with_drinks(rows, last, 0.2), 1),
        "drinking_places_per_person_using_bar_alcohol_prices_pct": round(100 * (bars - 1), 1),
        "peak_per_person": {"month": peak["month"], "index": peak["total"], "below_peak_pct": round(pct(series[-1]["total"], peak["total"]), 1)},
        "index_per_person": series,
    }


if __name__ == "__main__":
    results = analyze(load())
    (ROOT / "data" / "results.json").write_text(json.dumps(results, indent=1) + "\n")
    print("Wrote data/results.json")
