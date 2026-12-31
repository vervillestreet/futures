"""Draw the memo's chart from data/inputs.json and data/results.json. Needs matplotlib.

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


def adoption(inputs, r):
    first, final, n = inputs["total_benefits"]["first_year"] / 1e9, inputs["total_benefits"]["final_year"] / 1e9, inputs["years"]
    growth = (final / first) ** (1 / (n - 1))
    years = list(range(2027, 2027 + n))
    ottawa = [first * growth ** t for t in range(n)]
    slower = [f * min((t + 1) / inputs["united_kingdom"]["years_to_reach"], 1) for t, f in enumerate(ottawa)]
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.fill_between(years, slower, ottawa, color=BRONZE, alpha=0.16, lw=0)
    ax.plot(years, ottawa, color=BRONZE, lw=2)
    ax.plot(years, slower, color=GREEN, lw=2)
    ax.text(2027, 2.08, f"Ottawa's estimate: C${r['present_value_rebuilt_bn']:.1f} billion over ten years", color=BRONZE)
    ax.text(2030.4, 0.72, f"At Britain's pace: C${r['present_value_at_uk_pace_bn']:.1f} billion", color=GREEN)
    ax.set_ylim(0, 2.4)
    ax.set_xticks(years)
    ax.set_ylabel("C$ billions a year")
    save(fig, "benefits-by-pace", "Ottawa's estimate has nine million people using it from the first year",
         "Totals are present values at 7%. The lower line has use rising evenly to Ottawa's level in the eighth year.\n"
         "Canada Gazette, Part I, June 27, 2026; Verville Street calculations.", bottom=0.19)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    data = ROOT / "data"
    adoption(json.loads((data / "inputs.json").read_text()), json.loads((data / "results.json").read_text()))
