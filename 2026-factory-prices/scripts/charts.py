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


def split(r):
    rows = r["split"]
    x = range(len(rows))
    rest, metals = [s["rest"] for s in rows], [s["metals"] for s in rows]
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.bar(x, rest, color=GREEN, width=0.66)
    ax.bar(x, metals, bottom=rest, color=BRONZE, width=0.66)
    for i, s in enumerate(rows):
        ax.text(i, rest[i] + metals[i] + 0.15, f"{s['total']:.1f}", ha="center", va="bottom", fontsize=9)
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    ax.set_xticks(list(x), [names[int(s["month"][5:]) - 1] + ("\n" + s["month"][:4] if i < 2 else "") for i, s in enumerate(rows)])
    ax.set_ylim(0, 12.4)
    ax.set_ylabel("Percentage points")
    ax.text(-0.3, 11.3, "Metals such as gold and copper", color=BRONZE)
    ax.text(5.6, 11.3, "Everything else but energy", color=GREEN)
    save(fig, "metals-and-the-rest", "The part of factory inflation that isn’t metals has held near 5 points",
         "Statistics Canada, table 18-10-0265-01; Verville Street calculations. Industrial product prices excluding energy, year over year.\n"
         "The split uses our estimate that non-ferrous metals are 9.8% of the index.", bottom=0.23)


def since_2000(r):
    y = r["yearly"]
    x = [int(m[:4]) + (int(m[5:]) - 0.5) / 12 for m in y["months"]]
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot(x, y["producer"], color=BRONZE, lw=1.5)
    ax.plot(x, y["goods"], color=GREEN, lw=1.8)
    ax.axhline(0, color=MUTED, lw=0.7)
    ax.set_xlim(1999.8, 2027.4)
    ax.set_xticks(range(2000, 2027, 4))
    ax.set_ylim(-6.5, 16)
    ax.set_yticks([-5, 0, 5, 10, 15])
    ax.set_ylabel("Percent")
    ax.text(2010.2, 11.2, "Producer prices excluding energy", color=BRONZE)
    ax.text(2010.8, -4.2, "Goods in shops, excluding food and energy", color=GREEN)
    save(fig, "since-2000", "Factory prices swing widely, and shop prices follow by about a third as much",
         "Statistics Canada, tables 18-10-0265-01 and 18-10-0004-01. Change from a year earlier, January 2000 to November 2026.", bottom=0.15)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
    split(results)
    since_2000(results)
