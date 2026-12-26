"""Draw the report's charts from data/results.json. Needs matplotlib.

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


def deficit_bridge(r, folder, titled):
    c = r["changes"][0]
    start, end = -float(c["from"]["underlying"]), -float(c["to"]["underlying"])
    interest, core = float(c["change"]["interest"]), float(c["change"]["core"])
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    bars = [("2025-26\ndeficit", 0, start, GREY), ("More\ninterest", start, interest, BRONZE),
            ("Revenue growth\nbeyond programs", start + interest - core, core, GREEN),
            ("2030-31\ndeficit", 0, end, GREY)]
    for x, (label, base, height, colour) in enumerate(bars):
        ax.bar(x, height, bottom=base, width=0.5, color=colour)
        sign = {1: "+", 2: "\u2212"}.get(x, "")
        ax.text(x, base + height + 1.2, f"{sign}{height:.1f}", ha="center", weight="bold")
    for x, y in ((0, start), (1, start + interest), (2, end)):
        ax.plot([x + 0.25, x + 0.75], [y, y], color=RULE, lw=1)
    ax.set_xticks(range(4), [b[0] for b in bars], color=INK)
    ax.set_ylim(0, 66)
    ax.set_ylabel("CAD billions")
    fig.subplots_adjust(left=0.09, right=0.98)
    save(fig, "deficit-bridge", "Higher interest is the whole increase in Ottawa's underlying deficit",
         "Underlying deficit: before net actuarial gains and losses. Department of Finance Canada, Budget 2026,\n"
         "Annex 1, Table A1.8. Verville Street calculations.", folder, titled, foot=0.05)


def interest_share(r, folder, titled):
    s = r["share_of_revenue"]
    xs = [int(p["year"][:4]) for p in s["series"]]
    ys = [100 * float(p["share"]) for p in s["series"]]
    n = sum(p["kind"] == "actual" for p in s["series"])
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.plot(xs[:n], ys[:n], color=GREEN)
    ax.plot(xs[n - 1:], ys[n - 1:], color=GREEN, ls=(0, (2, 1.2)))
    for p, text, dx, dy, ha in ((s["peak"], "37.6 cents\n1990-91", 0.9, 0.2, "left"),
                                (s["low"], "5.9 cents\n2021-22", -0.9, -5.8, "right"),
                                (s["end"], "13.6 cents\n2030-31 forecast", 0, 1.6, "right")):
        x, y = int(p["year"][:4]), 100 * float(p["share"])
        ax.plot(x, y, "o", color=GREEN, ms=7, mec="white", mew=1.5)
        ax.text(x + dx, y + dy, text, ha=ha, va="bottom", fontsize=9.5, linespacing=1.2)
    ax.set_ylim(0, 44)
    ax.set_xlim(1982, 2031.5)
    ax.set_xticks([1985, 1995, 2005, 2015, 2025], ["1985-86", "1995-96", "2005-06", "2015-16", "2025-26"])
    ax.set_ylabel("Cents of each revenue dollar")
    fig.subplots_adjust(left=0.09, right=0.98)
    save(fig, "interest-share", "By 2030-31 interest takes the largest share of revenue since 2006-07",
         "Solid: actual. Dashed: Budget 2026 forecast. Department of Finance Canada, Fiscal Reference Tables\n"
         "(November 2026), Table 1; Budget 2026, Annex 1, Table A1.8. Verville Street calculations.", folder, titled)


def growth_by_line(r, folder, titled):
    names = {"Public debt charges": "Interest on the debt", "Old Age Security program": "Old Age Security",
             "Employment Insurance benefits": "Employment Insurance",
             "Canada-wide early learning and child care": "Early learning and child care",
             "Other direct program expenses": "Other direct programs", "Other transfer payments": "Other transfers"}
    rows = [(names.get(x["line"], x["line"]), 100 * float(x["annual_growth"])) for x in r["growth"]["lines"]][::-1]
    revenue = 100 * float(r["growth"]["revenue"])
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    ax.barh([a for a, _ in rows], [b for _, b in rows], height=0.56,
            color=[BRONZE if a.startswith("Interest") else GREEN for a, _ in rows])
    for i, (_, v) in enumerate(rows):
        ax.text(v + (0.15 if v > 0 else -0.15), i, f"{v:.1f}%".replace("-", "\u2212"), va="center",
                ha="left" if v > 0 else "right", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    ax.axvline(0, color=RULE, lw=1)
    ax.axvline(revenue, color=MUTED, lw=1.3, ls=(0, (5, 3)))
    ax.text(revenue + 0.15, 0.0, f"Revenue {revenue:.1f}%", color=MUTED, va="center")
    ax.grid(False)
    ax.set_xlim(-5.6, 10.6)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", colors=INK)
    fig.subplots_adjust(left=0.29, right=0.98)
    save(fig, "growth-by-line", "Interest grows more than twice as fast as revenue",
         "Average annual growth, 2026-27 to 2030-31. Lines published in Table A1.10; smaller transfers omitted.\n"
         "Department of Finance Canada, Budget 2026, Annex 1. Verville Street calculations.", folder, titled)


def operating_balance(r, folder, titled):
    rows = r["operating"]["years"]
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    for key, colour, label in (("reported", GREY, "As reported"),
                               ("without_add_back", GREEN, "Without the forgone tax added back")):
        shift = -0.19 if key == "reported" else 0.19
        for i, row in enumerate(rows):
            v = float(row[key])
            ax.bar(i + shift, v, width=0.35, color=colour, label=label if i == 0 else None)
            ax.text(i + shift, v + (0.6 if v > 0 else -0.6), f"{v:.1f}".replace("-", "\u2212"),
                    ha="center", va="bottom" if v > 0 else "top", fontsize=9)
    ax.axhline(0, color=MUTED, lw=0.9)
    ax.set_xticks(range(len(rows)), [x["year"] for x in rows])
    ax.set_ylim(-18, 30)
    ax.set_ylabel("CAD billions")
    ax.spines["bottom"].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    fig.subplots_adjust(left=0.09, right=0.98)
    save(fig, "operating-balance", "Without forgone tax added back, 2027-28 is an operating deficit",
         "Department of Finance Canada, Budget 2026, Annex 1, Tables A1.6 and A1.8.\n"
         "Verville Street calculations.", folder, titled)


def render(folder, titled=True):
    folder.mkdir(parents=True, exist_ok=True)
    results = json.loads((ROOT / "data" / "results.json").read_text())
    for draw in (deficit_bridge, interest_share, growth_by_line, operating_balance):
        draw(results, folder, titled)


if __name__ == "__main__":
    render(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "charts")
