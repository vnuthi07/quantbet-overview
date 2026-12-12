"""Rebuild the MMA walk-forward chart from assets/metrics/mma_backtest.json.

    python scripts/build_charts.py

Writes: assets/charts/mma_walkforward_by_year.png
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets"

SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9"
BLUE, ORANGE = "#2a78d6", "#eb6834"

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
})


def _title(ax, title, sub):
    ax.text(0, 1.14, title, transform=ax.transAxes, fontsize=13, fontweight="bold", color=INK, va="bottom")
    ax.text(0, 1.06, sub, transform=ax.transAxes, fontsize=9.5, color=INK2, va="bottom")


def _save(fig, name):
    fig.savefig(A / "charts" / name, dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- MMA walk-forward
m = json.load(open(A / "metrics" / "mma_backtest.json"))
by = pd.DataFrame(m["backtest"]["by_year"])
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.axhline(np.log(2), color=MUTED, lw=1.2, ls=(0, (4, 3)))
ax.text(by.year.min(), np.log(2) + 0.002, f"coin flip = {np.log(2):.3f}", fontsize=9, color=INK2, va="bottom")
ax.plot(by.year, by.glicko, color=ORANGE, lw=2)
ax.plot(by.year, by.model, color=BLUE, lw=2)
ax.scatter(by.year, by.glicko, s=22, color=ORANGE, edgecolor=SURFACE, linewidth=1.2, zorder=3)
ax.scatter(by.year, by.model, s=22, color=BLUE, edgecolor=SURFACE, linewidth=1.2, zorder=3)
last = by.iloc[-1]
ax.annotate("full model", (last.year, last.model), xytext=(8, 0), textcoords="offset points", va="center",
            fontsize=10, color=INK, fontweight="bold")
ax.annotate("Glicko-2 only", (last.year, last.glicko), xytext=(8, 0), textcoords="offset points", va="center",
            fontsize=10, color=INK)
ax.set_xlim(by.year.min() - 0.3, by.year.max() + 2.6)
ax.set_xticks(list(range(int(by.year.min()), int(by.year.max()) + 1, 2)))
ax.set_ylabel("log-loss per fight (lower is better)")
ax.yaxis.grid(True, color=GRID, lw=0.6)
ax.set_axisbelow(True)
bt_m = m["backtest"]
_title(ax, "MMA win model: walk-forward log-loss by year",
       f"{bt_m['n']:,} fights, refit every {bt_m['refit_days']} days, each fight predicted from earlier fights only")
_save(fig, "mma_walkforward_by_year.png")

