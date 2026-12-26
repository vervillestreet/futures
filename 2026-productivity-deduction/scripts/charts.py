"""Draw the report's charts from data/. Needs matplotlib.

    python scripts/charts.py
"""
import json
from pathlib import Path
import sys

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
    "axes.axisbelow": True, "lines.linewidth": 2.2,
})


def save(fig, name, title, source, folder, titled, foot=0.0):
    """Write the chart; the version for the web carries its title and source.

    foot is extra room under the axis, for charts with an axis title.
    """
    if titled:
        fig.text(0.02, 0.965, title, fontsize=13.5, weight="bold", va="top")
        fig.text(0.02, 0.025, source, fontsize=8, color=MUTED, va="bottom", linespacing=1.4)
        fig.subplots_adjust(top=0.84, bottom=0.2 + foot)
    else:
        fig.subplots_adjust(top=0.97, bottom=0.09 + foot)
    fig.savefig(folder / f"{name}.png", dpi=200, facecolor="white")
    plt.close(fig)


def tax_by_year(r, folder, titled):
    values = [float(v) / 1000 for v in r["cases"][0]["by_year"][:12]]
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.bar(range(1, 13), values, width=0.55, color=[GREEN if v > 0 else BRONZE for v in values])
    for i in (0, 1, 2):
        v = values[i]
        ax.text(i + 1, v + (2 if v > 0 else -2), f"{v:+.0f}".replace("-", "\u2212"), ha="center",
                va="bottom" if v > 0 else "top", weight="bold")
    ax.text(4.2, 62, "Tax is 105,000 lower in year one", va="center")
    ax.text(4.2, -36, "and 105,000 higher in total over the years after", va="center")
    ax.axhline(0, color=MUTED, lw=0.9)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks(range(1, 13))
    ax.set_xlabel("Tax year after the purchase")
    ax.set_ylabel("Tax saved, CAD thousands")
    ax.set_ylim(-46, 120)
    fig.subplots_adjust(left=0.1, right=0.98)
    save(fig, "tax-by-year", "The deduction moves tax to later years; it does not cancel it",
         "CAD 1 million of Class 8 equipment, 15% federal rate, firm with enough income to use every deduction.\n"
         "Bill C-43 compared with current law. Verville Street calculations.", folder, titled, foot=0.055)


def gain_by_income(r, folder, titled):
    rows = r["by_income"]
    xs = [float(x["income"]) / 1000 for x in rows]
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    for key, colour in (("losses_carried_forward", GREEN), ("claims_stop_at_income", BRONZE)):
        ax.plot(xs, [float(x[key]["present_value"]) / 1000 for x in rows], color=colour)
    ax.text(420, 27.4, "Corporation: the unused deduction\nbecomes a loss, used later", va="center")
    ax.text(700, 11.5, "Individual: the claim stops\nat the business's income", va="center")
    ax.text(1200, 29.0, "27.8", ha="right", weight="bold")
    ax.set_xlim(90, 1210)
    ax.set_ylim(-0.6, 32)
    ax.set_xticks([200, 400, 600, 800, 1000, 1200], ["200", "400", "600", "800", "1,000", "1,200"])
    ax.set_xlabel("Taxable income each year before the deduction, CAD thousands")
    ax.set_ylabel("Gain today, CAD thousands")
    fig.subplots_adjust(left=0.09, right=0.98)
    save(fig, "gain-by-income", "Firms with little income gain only if they can carry a loss forward",
         "Value today of the change in timing on CAD 1 million of Class 8 equipment, 15% federal rate, 8% discount\n"
         "rate, steady income. Verville Street calculations.", folder, titled, foot=0.055)


def sector_tax_rates(_, folder, titled):
    rows = json.loads((ROOT / "data" / "sector-tax-rates.json").read_text())["sectors"]
    rows = sorted(rows, key=lambda x: float(x["before"]) - float(x["after"]))
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    for i, x in enumerate(rows):
        a, b = float(x["before"]), float(x["after"])
        ax.plot([a, b], [i, i], color=GREY, lw=3, solid_capstyle="round", zorder=1)
        ax.plot(a, i, "o", color="white", mec=MUTED, mew=1.6, ms=8, zorder=2)
        ax.plot(b, i, "o", color=GREEN, ms=8.5, zorder=3)
        ax.text(27.5, i, f"\u2212{a - b:.1f}", ha="right", va="center", weight="bold")
    ax.set_yticks(range(len(rows)), [x["sector"] for x in rows], color=INK)
    ax.axvline(0, color=MUTED, lw=0.9)
    ax.grid(axis="x", color="#e6e8e5")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(-8, 28)
    ax.set_ylim(-0.6, len(rows) + 0.25)
    ax.set_xticks([-5, 0, 5, 10, 15, 20], ["\u22125%", "0%", "5%", "10%", "15%", "20%"])
    top = len(rows) - 0.25
    ax.plot(3.2, top, "o", color=GREEN, ms=8)
    ax.text(4, top, "With the deduction", va="center", fontsize=9.5)
    ax.plot(13.2, top, "o", color="white", mec=MUTED, mew=1.6, ms=8)
    ax.text(14, top, "Before", va="center", fontsize=9.5)
    ax.text(27.5, top, "Points", ha="right", va="center", fontsize=9.5)
    ax.spines["bottom"].set_visible(False)
    fig.subplots_adjust(left=0.285, right=0.98)
    save(fig, "sector-tax-rates", "Manufacturing, where machinery is already written off, gains least",
         "Marginal effective tax rate on new investment. Department of Finance Canada, Budget 2026, Chart 1.1.", folder, titled)


def render(folder, titled=True):
    folder.mkdir(parents=True, exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text())
    for draw in (tax_by_year, gain_by_income, sector_tax_rates):
        draw(results, folder, titled)


if __name__ == "__main__":
    render(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "charts")
