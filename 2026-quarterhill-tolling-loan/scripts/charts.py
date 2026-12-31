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


def bars(ax, names, values, colours, label, room):
    ax.barh(range(len(names)), values, color=colours, height=0.62)
    for i, v in enumerate(values):
        ax.text(v + room * 0.012, i, label.format(v), va="center")
    ax.set_yticks(range(len(names)), names, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, room)
    ax.grid(False)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)


def earnings(r):
    need, target = r["ebitda_needed_usd_m"], r["target_ebitda_usd_m"]
    names = ["Earned in the last four quarters", "Needed, if US$20M of cash counts", "Needed, if no cash counts",
             "Company’s target, low end", "Company’s target, high end"]
    values = [r["trailing_ebitda_usd_m"], need["with_cash"], need["without_cash"], target["low"], target["high"]]
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    bars(ax, names, values, [GREY, BRONZE, BRONZE, GREEN, GREEN], "US${:.0f}M", 70)
    save(fig, "earnings-needed", "The debt needs earnings that Quarterhill doesn’t have on its own",
         "Quarterhill filings; Verville Street calculations. Needed means yearly adjusted EBITDA at which US$105 million of term debt\n"
         "meets a limit of 4.25 times.", left=0.32, bottom=0.17)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
    earnings(results)
