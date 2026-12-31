"""Check the benefit estimate behind Canada's proposed open banking rules.

Reads data/inputs.json and writes data/results.json. Standard library only.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def yearly(first, final, years):
    """Benefits that grow at a constant rate from the first year to the last."""
    growth = (final / first) ** (1 / (years - 1))
    return [first * growth ** t for t in range(years)]


def present_value(flows, rate):
    """Value today when the first year is discounted by one year, as the statement does."""
    return sum(f / (1 + rate) ** (t + 1) for t, f in enumerate(flows))


def ramp(flows, years_to_full):
    """The same flows when users arrive evenly over several years."""
    return [f * min((t + 1) / years_to_full, 1) for t, f in enumerate(flows)]


def rebuild_first_year(inputs):
    """Multiply out the inputs that the statement gives in its text."""
    s, users = inputs["stated_inputs"], inputs["population_15_plus_m"] * 1e6 * inputs["participation"]
    return {
        "Small-business bookkeeping": s["small_businesses"] * s["hours_saved_per_year"] * s["value_per_hour"],
        "Cheaper phone and internet plans": users * (s["mobile_saving"] * s["mobile_share_of_users"]
                                                     + s["broadband_saving"] * s["broadband_share_of_users"]),
        "Wider access to credit": users * s["credit_benefit_per_person"] * s["credit_share_of_users"],
        "Unused subscriptions cancelled": users * s["subscription_saving"] * s["subscription_share_of_users"],
        "Better savings rates": users * s["savings_benefit_per_person"] * s["savings_share_of_users"],
    }


def analyze(inputs):
    total, rate, uk = inputs["total_benefits"], inputs["discount_rate"], inputs["united_kingdom"]
    flows = yearly(total["first_year"], total["final_year"], inputs["years"])
    rebuilt, entry = rebuild_first_year(inputs), inputs["entry"]
    return {
        "present_value_rebuilt_bn": round(present_value(flows, rate) / 1e9, 2),
        "present_value_at_uk_pace_bn": round(present_value(ramp(flows, uk["years_to_reach"]), rate) / 1e9, 1),
        "first_year_present_value_bn": round(flows[0] / (1 + rate) / 1e9, 2),
        "share_of_benefits_pct": {k: round(100 * b["present_value"] / total["present_value"]) for k, b in inputs["benefits"].items()},
        "first_year_m": {k: {"published": round(b["first_year"] / 1e6), "rebuilt": round(rebuilt[k] / 1e6),
                             "published_over_rebuilt": round(b["first_year"] / rebuilt[k], 2)} for k, b in inputs["benefits"].items()},
        "small_business_gap_m": round((inputs["benefits"]["Small-business bookkeeping"]["first_year"]
                                       - rebuilt["Small-business bookkeeping"]) / 1e6),
        "uk_users_share_pct": round(100 * uk["users_m"] / uk["population_15_plus_m"]),
        "annual_cost_over_application_fee": round(entry["average_annual_cost_small_business"] / entry["application_fee"]),
        "benefit_cost_ratio_published": round(total["present_value"] / inputs["total_costs_present_value"]),
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "inputs.json").read_text())
    results = analyze(data)
    (ROOT / "data" / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))
