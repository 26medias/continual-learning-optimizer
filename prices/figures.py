"""Regenerate both illustrations from the specified envelopes and exact solver."""

from fractions import Fraction as F
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from batch import solve
from check import hard_cell
from selection import opt

DEST = Path(__file__).parent
INK, SEA, COPPER = "#142d41", "#047464", "#bc542e"
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.edgecolor": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "font.family": "DejaVu Sans",
    }
)
meta = {"CreationDate": None, "ModDate": None}


def dual(items, x):
    return x + sum(float(w) * np.maximum(0, float(s) - x) for w, s in items)


fig, (ax, at) = plt.subplots(
    1, 2, figsize=(8.3, 2.84), gridspec_kw={"width_ratios": [1.1, 1]}
)
low, high = hard_cell(F(9), F(1, 10), F(1, 2), F(1, 20))
x = np.linspace(-0.012, 0.76, 1001)
ax.fill_between(x, dual(low, x), dual(high, x), color="#f9e2cd")
for items, color, name in [
    (low, INK, "Lower completion"),
    (high, COPPER, "Higher completion"),
]:
    ax.plot(x, dual(items, x), color=color, lw=2.2, ls="--" if items is high else "-")
    print(name, items, opt(items, 1))
points = np.array([0, 0.1, 0.5, 0.7])
ax.scatter(
    points,
    dual(low, points),
    color=SEA,
    s=38,
    zorder=4,
    edgecolor="white",
    linewidth=0.8,
)
ax.annotate(
    "Same replies",
    (0.1, 0.5),
    (0.16, 0.92),
    color=SEA,
    arrowprops={"arrowstyle": "->", "color": SEA},
)
ax.text(0.185, 0.535, "0.475", color=COPPER, weight="bold")
ax.text(0.20, 0.105, "1/6", color=INK, weight="bold")
ax.set(
    xlabel="Price",
    ylabel="Dual value",
    ylim=(0, 1.15),
    xlim=(-0.028, 0.76),
    xticks=[0, 0.1, 0.3, 0.5, 0.7],
)
aa = [F(1, 2), F(1, 4), F(1, 100), F(1, 10**6), F(1, 10**12)]
for a, col in zip([aa[0], aa[2], aa[3]], [INK, SEA, COPPER]):
    bs = [0, 1, 2, 3, 4, 6, 8, 12, 16]
    vs = [float(solve(a, b, 22)[0]) for b in bs]
    at.plot(bs, vs, "o-", color=col, lw=1.7, ms=3)
    at.annotate(
        {aa[0]: "50%", aa[2]: "1%", aa[3]: "One in a million"}[a],
        (bs[-1], vs[-1]),
        xytext=(0, -13),
        textcoords="offset points",
        ha="right",
        color=col,
    )
at.set(
    xlabel="Simultaneous prices after the mean",
    ylabel="Guaranteed fraction",
    xlim=(-0.5, 16.5),
    ylim=(-0.02, 1.05),
    xticks=[0, 4, 8, 12, 16],
)
fig.tight_layout(pad=0.3, w_pad=2)
fig.savefig(DEST / "prices-figure.pdf", metadata=meta)
