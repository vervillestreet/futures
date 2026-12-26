"""Draw the report's charts from data/inputs.json and data/results.json. Needs matplotlib.

    python scripts/charts.py
"""
from datetime import date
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


def day(text):
    return date.fromisoformat(text).toordinal()


def timeline(data, r):
    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    rows = [[(a["start"], a["stage"], GREY), (a["stage"], a["end"], BLUE)] for a in data["earlier_applicants"]]
    rows.append([(data["framework_opened"], data["beacon"]["first_notice"], GREY),
                 (data["beacon"]["first_notice"], r["phase_2_ends"], GREEN), (r["phase_2_ends"], r["earliest_opening"], BRONZE)])
    for i, parts in enumerate(rows):
        for start, end, colour in parts:
            ax.barh(i, day(end) - day(start), left=day(start), color=colour, height=0.45)
    for i, (a, text) in enumerate(zip(data["earlier_applicants"], ("Application to incorporation", "Before public notice"))):
        ax.text((day(a["start"]) + day(a["stage"])) / 2, i, text, ha="center", va="center")
        ax.text(day(a["end"]) + 30, i, a["end_label"], va="center", color=MUTED)
    ax.text(day(r["earliest_opening"]), 2.42, "earliest Apr 2028", ha="right", color=BRONZE)
    ax.set_yticks(range(3), [a["name"] for a in data["earlier_applicants"]] + ["Beacon"], color=INK)
    ax.set_ylim(2.6, -0.45)
    ax.set_xticks([day(f"{y}-01-01") for y in range(2019, 2029)], range(2019, 2029))
    ax.set_xlim(day("2019-01-01"), day("2028-09-01"))
    ax.grid(axis="x")
    ax.grid(False, axis="y")
    save(fig, "timeline", "Earlier applicants spent years before the stage Beacon has reached",
         "Blue: after incorporation for Questrade, after public notice for KOHO. Their 2019 and 2022 starts are placed at mid-year.\n"
         "Beacon's dates from January 2027 are the earliest possible. BetaKit; Canada Gazette; OSFI; Beacon.", left=0.11, bottom=0.2)


if __name__ == "__main__":
    (ROOT / "charts").mkdir(exist_ok=True)
    timeline(json.loads((ROOT / "data" / "inputs.json").read_text()), json.loads((ROOT / "data" / "results.json").read_text()))
