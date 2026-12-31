"""What a loan against the federal carbon capture credit can support.

Reads data/inputs.json and writes data/results.json. Standard library only.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def credit(spending, rate):
    """Refundable credit on eligible direct air capture equipment."""
    return spending * rate


def spending_for(credit_amount, rate):
    """Eligible spending that earns a given credit."""
    return credit_amount / rate


def own_cash(rate, loan_share, spending=100.0):
    """Cash the company puts up per C$100 of equipment while it waits for the refund."""
    return spending - loan_share * credit(spending, rate)


def interest(amount, annual_rate, months):
    """Simple interest over the wait."""
    return amount * annual_rate * months / 12


def analyze(inputs):
    full = inputs["credit_rates"]["full"]
    low = inputs["credit_rates"]["without_labour_conditions"]
    cost = inputs["project_cost_cad_m"]["value"]
    loan = inputs["smallest_eight_figure_loan_cad_m"]["value"]
    grant = inputs["private_grant"]
    wait = interest(loan, inputs["prime_rate"]["value"], inputs["wait_months"]["value"])
    return {
        "credit_ceiling_on_project_cad_m": {
            "full_rate": round(credit(cost, full), 1),
            "without_labour_conditions": round(credit(cost, low), 1),
        },
        "spending_behind_10m_of_credit_cad_m": {
            "full_rate": round(spending_for(loan, full), 1),
            "without_labour_conditions": round(spending_for(loan, low), 1),
        },
        "share_of_credit_lost_without_labour_conditions_pct": round(100 * (full - low) / full, 1),
        "interest_on_10m_while_waiting_cad_m": round(wait, 2),
        "interest_share_of_credit_pct": round(100 * wait / loan, 1),
        "grant_cad_m": round(grant["usd_m"] * grant["cad_per_usd"], 1),
        "own_cash_per_100_of_equipment": {
            "no_loan": 100.0,
            "full_rate_loan_80pct": round(own_cash(full, 0.8), 1),
            "full_rate_loan_100pct": round(own_cash(full, 1.0), 1),
            "low_rate_loan_80pct": round(own_cash(low, 0.8), 1),
            "low_rate_loan_100pct": round(own_cash(low, 1.0), 1),
        },
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "inputs.json").read_text())
    results = analyze(data)
    (ROOT / "data" / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))
