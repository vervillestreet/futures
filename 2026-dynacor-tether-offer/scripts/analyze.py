"""How far Tether can go below 20% of Dynacor, and what that is worth in votes.

Reads data/inputs.json and writes data/results.json. Standard library only.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def largest_holding_below(limit, shares):
    """Largest whole number of shares that is less than the limit."""
    edge = limit * shares
    return int(edge) if int(edge) < edge else int(edge) - 1


def share_accepted(offered, maximum):
    """Part of each holder's tendered shares that is bought when purchases are pro rata."""
    return min(1.0, maximum / offered) if offered else 1.0


def others_needed(votes_cast, block):
    """Share of all the other votes that a block needs beside it for a majority."""
    majority = votes_cast // 2 + 1
    return max(majority - block, 0) / (votes_cast - block)


def analyze(inputs):
    shares = inputs["shares_outstanding"]["value"]
    cap = largest_holding_below(inputs["limit"]["value"], shares)
    now = inputs["tether_shares_dec_24"]["value"]
    maximum = cap - now
    others = shares - now
    price = inputs["offer_history"][-1]["price_cad"]
    market = inputs["market_price_cad"]["value"]
    votes = inputs["june_2026_meeting"]["votes_per_director"]
    takeup = {}
    for pct in (5, 10, 25, 50, 75, 100):
        accepted = share_accepted(others * pct / 100, maximum)
        takeup[str(pct)] = {"accepted_pct": round(100 * accepted, 1), "extra_cad_per_1000_shares": round(1000 * accepted * (price - market), 0)}
    return {
        "largest_holding_below_20pct": cap,
        "offer_plus_holding": [h["tether_shares"] + h["offer_maximum"] for h in inputs["offer_history"]],
        "tether_share_now_pct": round(100 * now / shares, 1),
        "offer_maximum_after_dec_24": maximum,
        "offer_cost_cad_m": round(maximum * price / 1e6, 1),
        "other_shares": others,
        "all_bought_up_to_pct_of_other_shares": round(100 * maximum / others, 1),
        "takeup": takeup,
        "premium_to_market_pct": round(100 * (price / market - 1), 1),
        "june_turnout_pct": round(100 * votes / shares, 1),
        "vote_share_at_june_turnout_pct": {"now": round(100 * now / votes, 1), "at_cap": round(100 * cap / votes, 1)},
        "turnout_below_which_cap_blocks_two_thirds_pct": round(100 * 3 * cap / shares, 1),
        "others_needed_to_win_a_majority_pct": {"now": round(100 * others_needed(votes, now), 1), "at_cap": round(100 * others_needed(votes, cap), 1)},
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))
    results = analyze(data)
    (ROOT / "data" / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
