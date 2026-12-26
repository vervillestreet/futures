"""Compare Arca's price and Frontier's deliveries with the rest of its contracts.

Reads data/inputs.json and writes data/results.json. Standard library only.

    python scripts/analyze.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "inputs.json"
RESULTS = ROOT / "data" / "results.json"
TODAY = 2026


def analyze(data):
    a, rows = data["arca"], data["contracts"]["rows"]
    value, tonnes = float(a["usd_millions"]), a["tonnes"]
    fx = float(data["exchange_rate"]["cad_per_usd"])

    priced = [dict(r, price=float(r["usd_millions"]) * 1e6 / r["tonnes_at_signing"]) for r in rows if r["tonnes_at_signing"]]
    priced.sort(key=lambda r: -r["price"])
    others = [r for r in priced if r["seller"] != "Arca"]
    average = sum(float(r["usd_millions"]) for r in others) * 1e6 / sum(r["tonnes_at_signing"] for r in others)
    price = value * 1e6 / tonnes

    listed = [dict(r, delivered=float(r["delivered"])) for r in rows if r["contracted_now"]]
    contracted, delivered = sum(r["contracted_now"] for r in listed), sum(r["delivered"] for r in listed)
    largest = max(listed, key=lambda r: r["delivered"])
    gone = [r for r in rows if not r["contracted_now"] and r["method"] == "Direct air capture"]

    years = range(a["first_year"], a["last_year"] + 1)
    a_year = value / len(years)
    plant = a["plant_tonnes_a_year"]
    rest = float(a["total_sales_signed_cad_millions"]) - value * fx
    federal = float(data["federal_commitment_cad_millions"]["value"]) * 1e6 / (price * fx)
    return {
        "price": {"usd": round(price), "cad": round(price * fx), "average_of_others": round(average),
                  "above_average": round(price / average - 1, 2), "other_contracts": len(others),
                  "by_seller": {r["seller"]: round(r["price"]) for r in priced}},
        "value_today": {rate: round(sum(a_year / (1 + float(rate)) ** (y - TODAY) for y in years)) for rate in data["discount_rates"]},
        "revenue_a_year": round(a_year, 1),
        "share_of_plant_sold": round(tonnes / (plant * len(years)), 2),
        "delivery": {"sellers": len(listed), "contracted": round(contracted), "delivered": round(delivered),
                     "share": round(delivered / contracted, 3), "largest": largest["seller"],
                     "largest_share": round(largest["delivered"] / delivered, 2),
                     "share_without_largest": round((delivered - largest["delivered"]) / (contracted - largest["contracted_now"]), 3),
                     "by_seller": {r["seller"]: round(r["delivered"] / r["contracted_now"], 5) for r in sorted(listed, key=lambda r: -r["delivered"] / r["contracted_now"])}},
        "no_longer_listed": {"sellers": [r["seller"] for r in gone], "usd_millions": round(sum(float(r["usd_millions"]) for r in gone), 1),
                             "tonnes": sum(r["tonnes_at_signing"] for r in gone)},
        "rest_of_sales": {"frontier_cad_millions": round(value * fx), "usd_a_tonne_if_all_microsoft": round(rest / fx * 1e6 / a["microsoft_tonnes"])},
        "federal_commitment": {"tonnes": round(federal), "months_of_output": round(12 * federal / plant, 1)},
    }


if __name__ == "__main__":
    RESULTS.write_text(json.dumps(analyze(json.loads(DATA.read_text())), indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {RESULTS.relative_to(ROOT)}")
