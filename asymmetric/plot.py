"""Draw the error curves using only the certified upper endpoints in error.csv."""

from pathlib import Path
import os
import csv

os.environ.setdefault("SOURCE_DATE_EPOCH", "1798060800")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
ink, muted, teal = "#142d41", "#516783", "#047464"
plt.rcParams.update(
    {
        "font.size": 9,
        "font.family": "DejaVu Sans",
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": muted,
        "ytick.color": muted,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#c6d0db",
        "pdf.fonttype": 42,
    }
)
with (ROOT / "error.csv").open() as f:
    data = {
        (int(row["denominator"]), int(row["depth"])): float(row["error_upper"]) * 100
        for row in csv.DictReader(f)
    }
fig, ax = plt.subplots(figsize=(7.1, 2.72))
ax.set_yscale("log")
ax.set(
    xlim=(0.8, 16.25),
    ylim=(0.05, 130),
    yticks=(0.1, 1, 10, 100),
    yticklabels=["0.1%", "1%", "10%", "100%"],
    xticks=range(1, 17),
    xlabel="Splits along the target branch",
    ylabel="Remaining error",
)
ax.tick_params(which="both", length=0, pad=5)
ax.grid(axis="y", color="#e5eaef", lw=0.65)
ax.axhline(1, color="#7d8ca7", lw=0.85, ls=(0, (3, 4)))
x = np.arange(1, 17)
for t, color, name in [
    (2, teal, "50%"),
    (5, "#1e63aa", "20%"),
    (20, "#6d4d9b", "5%"),
    (100, "#bb4714", "1%"),
    (1000, "#996609", "0.1%"),
]:
    y = np.array([data[t, i] for i in x])
    cut = x[y <= 1][0]
    ax.plot(x, y, label=name, color=color, lw=1.65, marker="o", markersize=2.2)
    ax.scatter(
        [cut],
        [y[cut - 1]],
        s=28,
        edgecolors="white",
        linewidths=0.7,
        color=color,
        zorder=10,
    )
ax.legend(
    loc="lower center",
    bbox_to_anchor=(0.5, 1.0),
    ncol=5,
    frameon=False,
    handlelength=1.8,
    columnspacing=1.6,
    handletextpad=0.6,
)
ax.text(1.04, 1.36, "1% remaining", color=muted, fontsize=8)
for fmt in ["pdf", "png"]:
    fig.savefig(ROOT / ("curves." + fmt), bbox_inches="tight", pad_inches=0.04, dpi=190)
