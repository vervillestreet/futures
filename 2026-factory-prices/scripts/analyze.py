"""How much of a rise in producer prices reaches the price of goods in Canadian shops.

Reads data/canada-monthly.csv and data/sources.json and writes data/results.json.
Standard library only.
"""
import csv
import json
from pathlib import Path
from statistics import correlation, linear_regression

ROOT = Path(__file__).resolve().parents[1]
PANDEMIC = ("2020-03", "2024-06")  # months of consumer prices left out of the second estimate


def shift(month, k):
    year, mm = map(int, month.split("-"))
    n = year * 12 + mm - 1 + k
    return f"{n // 12}-{n % 12 + 1:02d}"


def yearly_change(series):
    return {m: 100 * (v / series[shift(m, -12)] - 1) for m, v in series.items() if shift(m, -12) in series}


def fit(cause, effect, lag, skip=None):
    """Straight line from producer prices to consumer goods prices `lag` months later."""
    months = [m for m in cause if shift(m, lag) in effect and not (skip and skip[0] <= shift(m, lag) <= skip[1])]
    x, y = [cause[m] for m in months], [effect[shift(m, lag)] for m in months]
    line = linear_regression(x, y)
    return {"lag": lag, "correlation": correlation(x, y), "slope": line.slope, "intercept": line.intercept, "months": len(months)}


def metals_points(month, metals, total, weight, base="2023-01"):
    """Percentage points that metals add to the yearly change in the total."""
    before = shift(month, -12)
    return 100 * weight * (metals[month] - metals[before]) / metals[base] / (total[before] / total[base])


def load():
    with open(ROOT / "data" / "canada-monthly.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {k: {r["month"]: float(r[k]) for r in rows if r[k]} for k in rows[0] if k != "month"}


def analyze(series, sources):
    producer = yearly_change(series["producer_prices_ex_energy"])
    goods = yearly_change(series["cpi_core_goods"])
    lags = [fit(producer, goods, lag) for lag in range(0, 25)]
    best = max(lags, key=lambda f: f["correlation"])
    calm = fit(producer, goods, best["lag"], PANDEMIC)
    last = max(producer)
    recent = {m: v for m, v in producer.items() if m > shift(last, -12)}
    peak = max(recent, key=recent.get)
    weight = {k: sources["metals_weight"][k] / 100 for k in ("percent", "low", "high")}
    parts = lambda m, w: metals_points(m, series["non_ferrous_metals"], series["producer_prices_ex_energy"], w)
    say = lambda f, x: f["intercept"] + f["slope"] * x
    out = lambda f: {"slope": round(f["slope"], 2), "intercept": round(f["intercept"], 2), "correlation": round(f["correlation"], 2), "months": f["months"]}
    basket = sources["basket_weight"]["percent"] / 100
    now = goods[last]
    ahead = {"all_months": say(best, producer[peak]), "without_pandemic": say(calm, producer[peak])}
    check = shift(last, -best["lag"])
    return {
        "latest_month": last,
        "latest": {k: round(yearly_change(series[k])[last], 1) for k in series},
        "peak": {"month": peak, "producer_prices_ex_energy": round(producer[peak], 1)},
        "best_lag_months": best["lag"],
        "all_months": out(best),
        "without_pandemic": out(calm),
        "peak_reaches_shops": shift(peak, best["lag"]),
        "goods_inflation_after_peak": {k: round(v, 1) for k, v in ahead.items()},
        "effect_on_total_inflation_points": {k: round(basket * (v - now), 2) for k, v in ahead.items()},
        "goods_inflation_from_latest": {"month": shift(last, best["lag"]), "all_months": round(say(best, producer[last]), 1), "without_pandemic": round(say(calm, producer[last]), 1)},
        "check_on_latest": {"producer_prices_in": check, "value": round(producer[check], 1), "all_months": round(say(best, producer[check]), 1), "without_pandemic": round(say(calm, producer[check]), 1), "actual": round(now, 1)},
        "split": [{"month": m, "metals": round(parts(m, weight["percent"]), 1), "rest": round(producer[m] - parts(m, weight["percent"]), 1), "total": round(producer[m], 1)} for m in sorted(recent)],
        "metals_points_range": {m: [round(parts(m, weight[k]), 1) for k in ("low", "high")] for m in (peak, last)},
        "yearly": {"months": sorted(producer), "producer": [round(producer[m], 1) for m in sorted(producer)], "goods": [round(goods[m], 1) for m in sorted(producer)]},
    }


if __name__ == "__main__":
    results = analyze(load(), json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8")))
    (ROOT / "data" / "results.json").write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in results.items() if k != "yearly"}, indent=2))
