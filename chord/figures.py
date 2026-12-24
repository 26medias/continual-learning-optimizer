"""Two vector figures for the fixed-target preprint. Bounds come from the verifier."""

from pathlib import Path
import csv
import os

os.environ.setdefault("SOURCE_DATE_EPOCH", "1798060800")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

ROOT = Path(__file__).resolve().parent
INK = "#142d41"
RED = "#aa402d"
GREEN = "#047464"
GRAY = "#516783"
GOLD = "#96620C"
plt.rcParams.update(
    {
        "font.size": 9,
        "font.family": "DejaVu Sans",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": GRAY,
        "ytick.color": GRAY,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#c6d0db",
        "pdf.fonttype": 42,
    }
)


def save(f, name):
    f.savefig(ROOT / (name + ".pdf"), bbox_inches="tight", pad_inches=0.02)
    f.savefig(ROOT / (name + ".png"), bbox_inches="tight", pad_inches=0.04, dpi=170)
    plt.close(f)


def quotas():
    f, ax = plt.subplots(figsize=(7, 2.35))
    with (ROOT / "quotas.csv").open() as fh:
        rows = list(csv.DictReader(fh))
    with (ROOT / "bounds.csv").open() as fh:
        balanced = list(csv.DictReader(fh))
    for den, col, marker in [(2, GREEN, "o"), (5, GRAY, "s"), (20, GOLD, "D"), (100, RED, "^")]:
        values = balanced[:8] if den == 2 else [r for r in rows if r["denominator"] == str(den)]
        ax.plot(
            range(1, 9),
            [float(r["gain_lower"]) for r in values],
            color=col,
            marker=marker,
            lw=1.7,
            ms=5,
            label=f"{100 // den}%",
        )
    ax.set(
        xlim=(0.85, 8.15),
        ylim=(-0.035, 1.05),
        xticks=range(1, 9),
        yticks=[0, 0.25, 0.5, 0.75, 1],
        xlabel="Number of splits",
        ylabel="Guaranteed gain",
    )
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.tick_params(length=0, pad=5)
    ax.grid(axis="y", color="#e2e9ef", zorder=0, lw=0.7)
    ax.legend(loc="lower right", ncol=2, frameon=False, title="Target fraction", fontsize=8.5)
    save(f, "quota-plot")


def chord():
    f, ax = plt.subplots(figsize=(7, 2.6))
    w = np.array([0.12, 0.18, 0.32, 0.15, 0.23])
    scores = np.array([7, 4, 2, -3, -6])
    x = np.r_[0, w.cumsum()]
    y = np.r_[0, (w * (scores - w @ scores)).cumsum()]
    target = 0.5
    truth = np.interp(target, x, y)
    pred = target * y[3] / x[3]
    ax.plot(x, y, color=INK, lw=2.2, marker="o", ms=4)
    ax.plot([0, 1], [0, 0], color=GRAY, ls="--", lw=1)
    ax.plot(x[[0, 3, 5]], y[[0, 3, 5]], color=GREEN, lw=1.7)
    ax.hlines(y[3], 0.29, 0.86, colors=GRAY, ls=":", lw=1.0)
    ax.vlines(target, 0, truth, colors=RED, linestyles=":", lw=1.2)
    ax.plot([target, target], [pred, truth], color=RED, lw=3, marker="o", ms=5, zorder=8)
    ax.plot([x[3]], [y[3]], "o", color=GREEN, ms=6)
    ax.annotate(
        "Split at 0.62",
        xy=(x[3], y[3]),
        xytext=(6, 6),
        textcoords="offset points",
        color=GREEN,
        weight="bold",
    )
    ax.annotate(
        "Remaining gap",
        xy=(target, pred),
        xytext=(13, -16),
        textcoords="offset points",
        color=RED,
        arrowprops={"arrowstyle": "-", "color": RED},
    )
    ax.text(0.035, 1.45, "Exact value", color=INK)
    ax.text(0.295, 0.43, "New chord", color=GREEN)
    ax.text(0.72, 0.12, "Initial chord", color=GRAY)
    ax.set(
        xlim=(-0.025, 1.025),
        ylim=(-0.06, 2.27),
        xticks=[0, 0.5, 0.62, 1],
        xticklabels=["0", "Target", "0.62", "1"],
        ylabel="Excess selected sum",
        xlabel="Selected mass",
    )
    ax.set_yticks([0, 0.5, 1, 1.5, 2])
    ax.tick_params(length=0, pad=5)
    save(f, "chord-plot")


if __name__ == "__main__":
    chord()
    quotas()
