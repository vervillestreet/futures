"""Draw the report's charts from data/inputs.json. Needs matplotlib.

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


def change_by_line(data):
    lines = {k: float(v) for k, v in data["october_quarter"]["change_by_line"].items()}
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.bar(range(len(lines)), lines.values(), width=0.56, color=[GREEN, BRONZE, GREY, GREY, GREY])
    for i, v in enumerate(lines.values()):
        ax.text(i, v + (0.12 if v >= 0 else -0.12), f"{v:+.1f}".replace("-", "\u2212"), ha="center", va="bottom" if v >= 0 else "top")
    ax.axhline(0, color=MUTED, lw=0.9)
    ax.set_xticks(range(len(lines)), lines, color=INK)
    ax.set_ylim(-2.4, 6)
    ax.set_ylabel("C$ millions, change from a year earlier")
    ax.spines["bottom"].set_visible(False)
    save(fig, "change-by-line", "Hardware added more revenue than SaaS in the October quarter",
         "Total change C$7.3 million on C$48.6 million. Tecsys second-quarter fiscal 2027 results; Verville Street calculations.",
         bottom=0.15)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    change_by_line(json.loads((ROOT / "data" / "inputs.json").read_text()))
