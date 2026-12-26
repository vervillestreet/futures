"""Compare the C3i credit with what the new full write-off adds to current law.

Reads data/inputs.json and writes data/results.json. Standard library only.

    python scripts/analyze.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "inputs.json"
RESULTS = ROOT / "data" / "results.json"
YEARS = 60  # long enough for a declining balance to run out


def present_value_of_deductions(first_year, later_years, rate):
    """Value today of deducting one dollar of cost on a declining balance."""
    left, value = 1.0, 0.0
    for year in range(1, YEARS + 1):
        deduction = left * (first_year if year == 1 else later_years)
        left -= deduction
        value += deduction / (1 + rate) ** year
    return value


def analyze(data):
    cost, rate = data["example"]["purchase"], float(data["example"]["discount_rate"])
    credit, rule = data["credit"], data["write_off"]
    tax = float(rule["general_corporate_tax_rate"])
    out = {"credit": {}, "write_off_gain": {}}
    for item, excluded in credit["excluded_per_item"].items():
        out["credit"][item] = {place: round(float(r) * (cost - excluded), 2) for place, r in credit["rates"].items()}
        now = present_value_of_deductions(
            float(rule["first_year_now"][item]), float(rule["later_years_now"][item]), rate)
        new = present_value_of_deductions(float(rule["first_year_new"]), 1.0, rate)
        out["write_off_gain"][item] = round(cost * tax * (new - now))
    relief = sum(float(v) for v in data["flows"]["tax_relief"])
    cuts = sum(float(v) for v in data["flows"]["subsidy_cuts"])
    out["five_years"] = {"tax_relief": round(relief, 1), "subsidy_cuts": round(cuts, 1), "difference": round(relief - cuts, 1)}
    a_year = float(data["bridge"]["strategy_appropriations_five_years"]) / 5
    out["bridge"] = {"strategy_a_year": round(a_year, 1),
                     "share_of_one_year": round(float(data["bridge"]["bridge_2027_28"]) / a_year, 3)}
    return out


if __name__ == "__main__":
    RESULTS.write_text(json.dumps(analyze(json.loads(DATA.read_text())), indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {RESULTS.relative_to(ROOT)}")
