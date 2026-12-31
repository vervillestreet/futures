"""Draw the memo's charts from data/results.json. Needs matplotlib.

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
GREEN, BRONZE, GREY, BLUE = "#2f5d4e", "#c4843c", "#b9c0bb", "#7a8fb0"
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


SOURCE = "Statistics Canada, tables 21-10-0019-01, 18-10-0004-01 and 17-10-0009-01; Verville Street calculations."


def per_person(r):
    series = r["index_per_person"]
    x = [int(s["month"][:4]) + (int(s["month"][5:]) - 0.5) / 12 for s in series]
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    for key, colour, name, shift in (("limited_service", GREEN, "Counter service", 0), ("total", INK, "All", 3),
                                     ("full_service", BRONZE, "Full service", -3), ("drinking_places", BLUE, "Bars", 0)):
        y = [float("nan") if s[key] is None else s[key] for s in series]
        ax.plot(x, y, color=colour, lw=1.8)
        ax.text(x[-1] + 0.3, y[-1] + shift, f"{name} {y[-1]:.0f}", va="center", color=colour)
    ax.axhline(100, color=RULE, lw=0.9, zorder=1)
    ax.set_ylim(0, 150)
    ax.set_xlim(2001.7, 2033.5)
    ax.set_xticks(range(2002, 2027, 4))
    ax.set_ylabel("2001 = 100")
    save(fig, "sales-per-person", "Counter service is the only format that has grown much per person",
         "Twelve-month sales per person after menu prices, Québec. The full-service line breaks where December 2021 was too\n"
         "unreliable to publish. " + SOURCE, bottom=0.19, top=0.88)


def since_2019(r):
    change = r["since_2019"]
    total = change["formats"]["total"]
    names = ["Sales in dollars", "Menu prices", "Sales after prices", "Sales after prices, per person"]
    values = [total["sales_pct"], change["menu_prices_pct"], total["after_prices_pct"], total["after_prices_per_person_pct"]]
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    ax.barh(range(4), values, color=[GREEN, GREY, GREEN, BRONZE], height=0.62)
    for i, v in enumerate(values):
        ax.text(max(v, 0) + 0.7, i, f"{v:+.1f}%".replace("-", "\u2212"), va="center")
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.set_yticks(range(4), names, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(-9, 43)
    ax.grid(False)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    save(fig, "since-2019", "Since 2019, prices explain all of the growth",
         "Twelve months to October 2026 against twelve months to October 2019, Québec.\n" + SOURCE, left=0.29, bottom=0.18)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text())
    per_person(results)
    since_2019(results)
