"""Price the Tecsys offer and work out the margin that a given return needs.

Reads data/inputs.json and writes data/results.json. Standard library only.

    python scripts/analyze.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "inputs.json"
RESULTS = ROOT / "data" / "results.json"


def numbers(section):
    return {k: float(v) for k, v in section.items() if k != "source" and isinstance(v, str)}


def multiples(enterprise_value, revenue, recurring, ebitda):
    return {"revenue": round(enterprise_value / revenue, 1), "recurring": round(enterprise_value / recurring, 1),
            "ebitda": round(enterprise_value / ebitda, 1)}


def margin_needed(price, annual_return, years, multiple, revenue, growth):
    """EBITDA margin at exit that turns the price into the wanted return."""
    exit_value = price * (1 + annual_return) ** years
    return exit_value / multiple / (revenue * (1 + growth) ** years)


def analyze(data):
    offer, price, t, q = (numbers(data[k]) for k in ("offer", "prices", "tecsys", "october_quarter"))
    equity = offer["equity_fully_diluted"]
    net_cash = t["cash"] + t["short_term_investments"] - t["leases"]
    revenue = t["revenue_fiscal_2026"] + t["revenue_first_half_2027"] - t["revenue_first_half_2026"]
    before = equity * price["december_14"] / offer["per_share"]
    sizes = (revenue, t["recurring_saas_revenue"], t["adjusted_ebitda_trailing"])
    test = data["return_test"]
    growth = q["revenue"] - q["revenue_year_earlier"]
    hardware = q["hardware"] - q["hardware_year_earlier"]

    def ratio(deal, key):
        return round(float(deal["enterprise_value"]) / float(deal[key]), 1) if deal[key] else None

    return {
        "enterprise_value": round(equity - net_cash, 1),
        "trailing_revenue": round(revenue, 1),
        "trailing_margin": round(t["adjusted_ebitda_trailing"] / revenue, 3),
        "multiples_at_offer": multiples(equity - net_cash, *sizes),
        "multiples_before": multiples(before - net_cash, *sizes),
        "premium_to_december_14": round(offer["per_share"] / price["december_14"] - 1, 3),
        "premium_to_december_3": round(offer["per_share"] / price["december_3"] - 1, 3),
        "gap_to_offer": round(offer["per_share"] / price["december_24"] - 1, 3),
        "october_quarter": {
            "growth": round(growth / q["revenue_year_earlier"], 3),
            "growth_without_hardware": round((growth - hardware) / (q["revenue_year_earlier"] - q["hardware_year_earlier"]), 3),
            "hardware_share_of_growth": round(hardware / growth, 2)},
        "comparable_deals": {d["target"]: {k: ratio(d, k) for k in ("revenue", "recurring", "ebitda")}
                             for d in data["comparable_deals"]},
        "value_needed": {r: round(equity * (1 + float(r)) ** test["years"]) for r in test["annual_returns"]},
        "margin_needed": [
            {"annual_return": r, "exit_multiple": m,
             "by_growth": {g: round(margin_needed(equity, float(r), test["years"], m, revenue, float(g)), 2) for g in test["growth"]}}
            for r in test["annual_returns"] for m in test["exit_multiples"]],
    }


if __name__ == "__main__":
    RESULTS.write_text(json.dumps(analyze(json.loads(DATA.read_text())), indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {RESULTS.relative_to(ROOT)}")
