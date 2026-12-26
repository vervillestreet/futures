"""Draw the report's charts from data/inputs.json and data/results.json. Needs matplotlib.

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


def credit_and_write_off(r):
    credit, gain = r["credit"], r["write_off_gain"]
    values = [credit["manufacturing"]["Montréal"], gain["manufacturing"], credit["computers"]["Montréal"], gain["computers"]]
    rows = [0, 1, 2.5, 3.5]
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ax.barh(rows, values, color=[GREEN, BRONZE] * 2, height=0.78)
    for y, v in zip(rows, values):
        ax.text(v + 200, y, f"C${v:,.0f}", va="center")
    ax.set_yticks(rows, ["Machine: credit lost", "Write-off gain", "Computers: credit lost", "Write-off gain"], color=INK)
    ax.set_ylim(4.1, -0.6)
    ax.set_xlim(0, 16500)
    ax.set_xticks([])
    ax.grid(False)
    ax.spines["bottom"].set_visible(False)
    save(fig, "credit-and-write-off", "The write-off gives back little or nothing",
         "C$100,000 purchase in Montréal, in use in 2028, Québec tax only. The credit applies above C$12,500 for a machine\n"
         "and C$5,000 for computers. Québec tax-expenditure sheet 210408; Verville Street calculations.", left=0.24, bottom=0.17)


def tax_relief_and_cuts(data):
    flows = data["flows"]
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    for key, shift, colour, label in (("tax_relief", -0.2, GREEN, "New tax relief"),
                                      ("subsidy_cuts", 0.2, BRONZE, "Cuts to business subsidies")):
        for i, v in enumerate(float(x) for x in flows[key]):
            ax.bar(i + shift, v, width=0.38, color=colour, label=label if i == 0 else None)
            ax.text(i + shift, v + 20, f"{int(v + 0.5):,}", ha="center")
    ax.set_xticks(range(5), flows["years"], color=INK)
    ax.set_ylim(0, 1450)
    ax.set_yticks([])
    ax.grid(False)
    ax.legend(loc="upper left", ncol=2, frameon=False)
    save(fig, "tax-relief-and-cuts", "Tax relief outweighs subsidy cuts by C$2.8 billion over five years",
         "C$ millions, fiscal years ending March 31. Québec economic update, December 10, 2026, Table B.10.", left=0.03, bottom=0.15)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    credit_and_write_off(json.loads((ROOT / "data" / "results.json").read_text()))
    tax_relief_and_cuts(json.loads((ROOT / "data" / "inputs.json").read_text()))
