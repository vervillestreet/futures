"""Draw the memo's chart from data/results.json. Needs matplotlib.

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


def own_cash(r):
    cash = r["own_cash_per_100_of_equipment"]
    names = {"no_loan": "No loan", "low_rate_loan_80pct": "Loan for 80% of a 50% credit", "full_rate_loan_80pct": "Loan for 80% of a 60% credit",
             "low_rate_loan_100pct": "Loan for all of a 50% credit", "full_rate_loan_100pct": "Loan for all of a 60% credit"}
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.barh(range(len(names)), [cash[k] for k in names], color=[GREY] + [GREEN] * 4, height=0.62)
    for i, k in enumerate(names):
        ax.text(cash[k] + 1.2, i, f"C${cash[k]:.0f}", va="center")
    ax.set_yticks(range(len(names)), names.values(), color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, 112)
    ax.grid(False)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    save(fig, "own-cash", "A loan against the credit can halve the cash a company needs",
         "The company's own cash for each C$100 of equipment while it waits for the refund.\n"
         "The loan's real terms aren't public. Verville Street calculations.", left=0.29, bottom=0.16)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    own_cash(json.loads((ROOT / "data" / "results.json").read_text()))
