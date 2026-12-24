"""Render the rescaled error figure from the rational table."""

from pathlib import Path
import csv
import os

os.environ.setdefault("SOURCE_DATE_EPOCH", "1798060800")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
import numpy as np

ROOT = Path(__file__).resolve().parent
ink, red, green, gray = "#142d41", "#aa402d", "#047464", "#516783"
plt.rcParams.update(
    {
        "font.size": 9,
        "font.family": "DejaVu Sans",
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": gray,
        "ytick.color": gray,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#c6d0db",
        "pdf.fonttype": 42,
    }
)
with (ROOT / "scaled.csv").open() as f:
    rows = list(csv.DictReader(f))
x = np.array([int(row["depth"]) for row in rows])
y = np.array([float(row["2^k_error_lower"]) for row in rows])
grid = np.geomspace(4, 1024, 400)
f, ax = plt.subplots(figsize=(7, 2.40))
ax.set_xscale("log", base=2)
ax.plot(x, y, "o-", lw=1.7, color=green, ms=4)
ax.plot(grid, 0.25 + np.pi**2 / (8 * (grid + 1)), ls="--", color=red, lw=1.2)
ax.axhline(0.25, color=gray, lw=1, ls=":")
ax.set(
    xlim=(3.7, 1120),
    ylim=(0.23, 0.66),
    xticks=2 ** np.arange(2, 11),
    yticks=[0.25, 0.35, 0.45, 0.55, 0.65],
    xlabel="Splits, k   (log scale)",
    ylabel="Scaled midpoint error",
)
ax.xaxis.set_major_formatter(ScalarFormatter())
ax.grid(axis="y", color="#e2e9ef", zorder=0, lw=0.6)
ax.tick_params(length=0, pad=5)
ax.annotate(
    "Root calculation",
    (6, y[2]),
    (9, 0.57),
    arrowprops={"arrowstyle": "-", "color": green},
    color=green,
    weight="bold",
)
ax.annotate(
    "First-order expansion",
    (6, 0.25 + np.pi**2 / 56),
    (4.1, 0.287),
    arrowprops={"arrowstyle": "-", "color": red},
    color=red,
)
ax.annotate(
    "Limit = 1/4",
    (320, 0.25),
    (355, 0.35),
    arrowprops={"arrowstyle": "-", "color": gray},
    color=gray,
)
for fmt in ["pdf", "png"]:
    f.savefig(ROOT / ("scaled." + fmt), bbox_inches="tight", pad_inches=0.04, dpi=180)
