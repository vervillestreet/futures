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


def votes(r):
    cap = 20
    x = [t / 2 for t in range(70, 201)]
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot(x, [100 * cap / t for t in x], color=GREEN, lw=2)
    ax.axhline(100 / 3, color=BRONZE, lw=1.2, ls=(0, (4, 2.5)))
    ax.text(99.5, 100 / 3 + 1.4, "One-third, enough to block a two-thirds vote", ha="right", color=BRONZE)
    t, v = r["june_turnout_pct"], r["vote_share_at_june_turnout_pct"]["at_cap"]
    ax.plot(t, v, "o", color=GREEN, ms=6, mec="white")
    ax.annotate(f"June 2026 turnout: {v:.0f}% of votes", (t, v), xytext=(8, 22), textcoords="offset points", color=GREEN)
    ax.set_xlim(35, 100)
    ax.set_ylim(0, 60)
    ax.set_xlabel("Turnout, percent of all shares")
    ax.set_ylabel("Percent of votes cast")
    save(fig, "votes-by-turnout", "What just under 20% of the shares is worth in votes",
         "Dynacor, release, June 19, 2026; Verville Street calculations, as if Tether voted every share.", bottom=0.21)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
    votes(results)
