"""Draw the report's charts from data/results.json. Needs matplotlib.

    python scripts/charts.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]

# ---- shared look -----------------------------------------------------------
INK, MUTED, RULE = "#171b18", "#4e534f", "#c5cac6"
GREEN, BRONZE, GREY = "#2f5d4e", "#c4843c", "#b9c0bb"
installed = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({
    "font.family": [f for f in ("Geist", "Helvetica", "Arial", "DejaVu Sans") if f in installed],
    "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": RULE,
    "xtick.color": MUTED, "ytick.color": MUTED, "xtick.major.size": 0, "ytick.major.size": 0,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#e6e8e5", "grid.linewidth": 0.8,
    "axes.axisbelow": True, "text.parse_math": False,
})


def save(fig, name, title, source, left=0.09, bottom=0.2, top=0.86):
    """Write a chart that carries its title and source."""
    fig.text(0.02, 0.965, title, fontsize=13.5, weight="bold", va="top")
    fig.text(0.02, 0.025, source, fontsize=8, color=MUTED, va="bottom", linespacing=1.4)
    fig.subplots_adjust(left=left, right=0.98, top=top, bottom=bottom)
    fig.savefig(ROOT / "charts" / f"{name}.png", dpi=200, facecolor="white")
    plt.close(fig)


def bars(ax, names, values, colours, label, pad, limit):
    ax.barh(range(len(names)), values, color=colours, height=0.62)
    for i, v in enumerate(values):
        ax.text(v + pad, i, label(v), va="center", fontsize=9)
    ax.set_yticks(range(len(names)), names, color=INK, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, limit)
    ax.grid(False)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)


def price_by_seller(r):
    prices = r["price"]["by_seller"]
    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    bars(ax, prices, list(prices.values()), [BRONZE if n == "Arca" else GREEN if n == "44.01" else GREY for n in prices],
         lambda v: f"{v:,.0f}", 9, 1080)
    save(fig, "price-by-seller", "Only direct air capture and one other mineral project cost Frontier more",
         "US$ per tonne at signing: contract value divided by tonnes. Bronze is Arca, green the other mineral project. Stockholm Exergi\n"
         "is left out because its volume wasn't announced. Frontier announcements, 2023 to 2026; Verville Street calculations.",
         left=0.2, bottom=0.11, top=0.9)


def delivered_by_seller(r):
    shares = r["delivery"]["by_seller"]
    some = {n: 100 * v for n, v in shares.items() if v > 0}
    none = len(shares) - len(some)
    values = list(some.values()) + [0]
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    bars(ax, list(some) + [f"{none} others"], values, [BRONZE if n == "Arca" else GREEN for n in some] + [GREY],
         lambda v: "0" if v == 0 else f"{v:.1f}%" if v >= 0.95 else f"{v:.2f}%", 0.6, 50)
    save(fig, "delivered-by-seller", "Vaulted Deep is the only seller past 10%",
         "Delivered, percent of contracted tonnes, including small early purchases. Arca's 91 tonnes come from an earlier purchase.\n"
         "Frontier portfolio page, December 26, 2026; Verville Street calculations.", left=0.17, bottom=0.14)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text())
    price_by_seller(results)
    delivered_by_seller(results)
