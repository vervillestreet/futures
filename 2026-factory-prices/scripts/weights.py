"""Estimate the weight of non-ferrous metals in producer prices excluding energy.

Statistics Canada's download gives the total and its product groups but not the weights.
This finds the weights, none negative and adding up to one, whose average of the groups
follows the total most closely, over several windows. Needs numpy and scipy.

    python scripts/weights.py
"""
import csv
from pathlib import Path

import numpy as np
from scipy.optimize import nnls

ROOT = Path(__file__).resolve().parents[1]
METALS = "Primary non-ferrous metal products [P62]"


def estimate(rows, start):
    rows = [r for r in rows if r["month"] >= start]
    groups = [k for k in rows[0] if k not in ("month", "total_ex_energy")]
    a = np.array([[float(r[g]) / float(rows[0][g]) - 1 for g in groups] for r in rows])
    y = np.array([float(r["total_ex_energy"]) / float(rows[0]["total_ex_energy"]) - 1 for r in rows])
    weights, _ = nnls(np.vstack([a, 100 * np.ones(len(groups))]), np.append(y, 100))
    return dict(zip(groups, weights)), float(abs(a @ weights - y).max())


if __name__ == "__main__":
    with open(ROOT / "data" / "producer-price-groups.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for start in ("2022-01", "2023-01", "2024-01", "2025-01"):
        weights, miss = estimate(rows, start)
        print(f"from {start}: metals {100 * weights[METALS]:.1f}%, largest miss {100 * miss:.2f} points")
