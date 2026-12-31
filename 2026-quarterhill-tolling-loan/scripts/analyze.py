"""What the acquired tolling business has to earn for Quarterhill's debt to fit.

Reads data/inputs.json and writes data/results.json. Standard library only.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def total(series):
    return sum(v for k, v in series.items() if k != "source")


def ebitda_needed(net_debt, limit):
    """Yearly EBITDA at which net debt just meets the limit."""
    return net_debt / limit


def analyze(inputs):
    ebitda = total(inputs["adjusted_ebitda_usd_m"])
    revenue = total(inputs["revenue_usd_m"])
    debt = inputs["debt_usd_m"]["term_loan_may_2026"] + inputs["debt_usd_m"]["new_term_loan"]
    cash = inputs["cash_usd_m"]["value"]
    limit = inputs["leverage_limit"]["value"]
    target = inputs["combined_target"]
    low, high = (target["revenue_usd_m"] * target[k] for k in ("margin_low", "margin_high"))
    acquired_revenue = target["revenue_usd_m"] - revenue
    price = inputs["price_usd_m"]["cash"]
    shares = inputs["conduent_shares"]
    interest = debt * inputs["illustrative_interest_rate"]["value"]
    return {
        "trailing_ebitda_usd_m": round(ebitda, 1),
        "trailing_revenue_usd_m": round(revenue, 1),
        "term_debt_usd_m": round(debt, 1),
        "debt_to_trailing_ebitda": round(debt / ebitda, 1),
        "ebitda_needed_usd_m": {"with_cash": round(ebitda_needed(debt - cash, limit), 1), "without_cash": round(ebitda_needed(debt, limit), 1)},
        "gap_to_limit_usd_m": {"with_cash": round(ebitda_needed(debt - cash, limit) - ebitda, 1), "without_cash": round(ebitda_needed(debt, limit) - ebitda, 1)},
        "target_ebitda_usd_m": {"low": round(low, 1), "high": round(high, 1)},
        "debt_to_target_ebitda": {"low": round(debt / low, 1), "high": round(debt / high, 1)},
        "combined_margin_that_meets_limit_pct": {"with_cash": round(100 * ebitda_needed(debt - cash, limit) / target["revenue_usd_m"], 1), "without_cash": round(100 * ebitda_needed(debt, limit) / target["revenue_usd_m"], 1)},
        "acquired_revenue_usd_m": round(acquired_revenue, 0),
        "price_to_acquired_revenue": round(price / acquired_revenue, 2),
        "acquired_ebitda_needed_for_target_usd_m": {"low": round(low - ebitda, 0), "high": round(high - ebitda, 0)},
        "acquired_margin_needed_for_target_pct": {"low": round(100 * (low - ebitda) / acquired_revenue, 0), "high": round(100 * (high - ebitda) / acquired_revenue, 0)},
        "acquired_backlog_usd_m": round(inputs["backlog_usd_m"]["combined"] - inputs["backlog_usd_m"]["quarterhill_sep_30"], 0),
        "largest_contingent_stake_usd_m": round(shares["value_usd_m_sep_30"] * shares["largest_contingent_stake_pct"] / shares["stake_pct_in_june"], 1),
        "one_point_of_interest_usd_m": round(debt * 0.01, 2),
        "illustrative_interest_usd_m": round(interest, 1),
        "illustrative_interest_share_of_trailing_ebitda_pct": round(100 * interest / ebitda, 0),
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))
    results = analyze(data)
    (ROOT / "data" / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
