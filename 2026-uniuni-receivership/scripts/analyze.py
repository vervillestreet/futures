"""Who gets paid from UniUni's assets, at different recovery rates.

Reads data/inputs.json and writes data/results.json. Standard library only.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def waterfall(proceeds, costs, secured, unsecured):
    """Costs first, then the secured lender, then everyone else in proportion."""
    left = max(proceeds - costs, 0.0)
    to_secured = min(left, secured)
    to_unsecured = min(left - to_secured, unsecured)
    return to_secured, to_unsecured


def analyze(inputs):
    assets = {k: v for k, v in inputs["assets_book_usd_m"].items() if k != "source"}
    book = sum(assets.values())
    claims = inputs["claims_usd"]
    secured = claims["gofo_secured"] / 1e6
    unsecured = claims["unsecured_total"] / 1e6
    costs = inputs["receivership_cost_usd_m"]["value"]
    fx = inputs["exchange_rate"]["cad_per_usd"]
    loan = inputs["bank_loan_dec_16"]
    year = inputs["fiscal_2025_usd_m"]
    cases = []
    for pct in range(10, 101, 5):
        s, u = waterfall(book * pct / 100, costs, secured, unsecured)
        cases.append({"share_of_book_pct": pct, "secured_cents": round(100 * s / secured, 1), "unsecured_cents": round(100 * u / unsecured, 1)})
    return {
        "book_assets_usd_m": round(book, 1),
        "bank_loan_cad_m": round((loan["cad"] + loan["usd"] * fx) / 1e6, 1),
        "bank_loan_usd_m": round((loan["cad"] / fx + loan["usd"]) / 1e6, 1),
        "gofo_secured_usd_m": round(secured, 1),
        "unsecured_usd_m": round(unsecured, 1),
        "oakmount_share_of_unsecured_pct": round(100 * claims["oakmount_note"] / claims["unsecured_total"], 0),
        "receivables_to_secured": round(assets["accounts_receivable"] / secured, 2),
        "share_of_book_that_repays_secured_pct": round(100 * (secured + costs) / book, 0),
        "share_of_book_that_repays_everyone_pct": round(100 * (secured + costs + unsecured) / book, 0),
        "loss_per_dollar_of_revenue_cents": round(100 * year["net_loss"] / year["revenue"], 0),
        "recovery": cases,
    }


if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))
    results = analyze(data)
    (ROOT / "data" / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
