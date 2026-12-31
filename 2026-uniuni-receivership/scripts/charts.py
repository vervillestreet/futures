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


def recovery(r):
    rows = r["recovery"]
    x = [c["share_of_book_pct"] for c in rows]
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot(x, [c["secured_cents"] for c in rows], color=GREEN, lw=2)
    ax.plot(x, [c["unsecured_cents"] for c in rows], color=BRONZE, lw=2)
    ax.text(32, 88, "Secured loan", color=GREEN)
    ax.text(52, 42, "Unsecured creditors", color=BRONZE)
    ax.set_xlim(10, 80)
    ax.set_ylim(0, 106)
    ax.set_ylabel("Cents per dollar owed")
    ax.set_xlabel("Percent of book value that the assets fetch")
    save(fig, "recovery", "Ordinary creditors get nothing until assets fetch 31% of book",
         "FTI Consulting, Form 87 and creditor list, December 28, 2026; Verville Street calculations. We assume US$5 million of\n"
         "receivership costs and leave out interest and claims with legal priority.", bottom=0.25)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
    recovery(results)
