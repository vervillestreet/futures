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


def caps(r):
    names = ["Washington, stage B", "Ottawa, phase one", "Ottawa, phase two (average)", "Washington, first payment to Diraq", "Washington, stage C"]
    phase_one = r["canada_both_phases_cad_m"] - r["phase_two_average_per_company_cad_m"]
    values = [r["stage_b_cad_m"], phase_one, r["phase_two_average_per_company_cad_m"], r["diraq_first_award_cad_m"], r["stage_c_cad_m"]]
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    bars(ax, names, values, [BLUE, GREEN, GREEN, BLUE, BLUE], "C${:.0f}M", 500)
    save(fig, "support-per-company", "The last U.S. stage pays far more than either Canadian phase",
         "DARPA; Innovation, Science and Economic Development Canada; Diraq; Verville Street calculations. Most that one company\n"
         "can get, except Diraq’s first payment, at C$1.4378 per US dollar.", left=0.33, bottom=0.17)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
    caps(results)
