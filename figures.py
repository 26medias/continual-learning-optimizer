"""Generate the figures in the note from machine-readable study outputs."""

from pathlib import Path
import csv
import os

os.environ.setdefault("SOURCE_DATE_EPOCH", "1798060800")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

OUT = Path(__file__).parent / "results"
INK, TEAL, RED, SLATE, GOLD = "#173243", "#007664", "#b34425", "#566c80", "#8f6a20"
plt.rcParams.update(
    {
        "font.size": 8.3,
        "font.family": "DejaVu Sans",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": SLATE,
        "ytick.color": SLATE,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#9faeb8",
        "pdf.fonttype": 42,
        "axes.titlepad": 8,
    }
)


def chart(title_a, title_b):
    f, axes = plt.subplots(1, 2, figsize=(7.55, 2.55), layout="constrained")
    for ax, title in zip(axes, (title_a, title_b)):
        ax.set_title(title, loc="left", fontsize=9.3, color=INK, weight="bold")
        ax.tick_params(length=2, pad=4)
        ax.grid(axis="y", linewidth=0.6, color="#dce5ea")
        ax.set_axisbelow(True)
    return f, axes


def save(f, name):
    f.savefig(OUT / (name + ".pdf"), pad_inches=0.04, bbox_inches="tight")
    f.savefig(OUT / (name + ".png"), dpi=210, pad_inches=0.04, bbox_inches="tight")
    plt.close(f)


def tag(ax, where, label, color, offset, side="left"):
    ax.annotate(
        label,
        xy=where,
        xytext=offset,
        ha=side,
        va="center",
        color=color,
        fontsize=7.6,
        textcoords="offset points",
    )


def language():
    f, (a, b) = chart("A    Language transfer at step 96", "B    Detail near plain training")
    data = {
        r["method"]: (float(r["old"]), float(r["new"]))
        for r in csv.DictReader((OUT / "means-extra.csv").open())
        if r["direction"] == "both" and r["step"] == "96"
    }
    curve = (
        ["plain"]
        + [f"replay-{x}" for x in [0.5, 1, 2, 3, 5, 7.5, 10, 15]]
        + ["mix20", "replay-30", "mix50"]
    )
    for ax in [a, b]:
        ax.set_xlabel("Old text loss (bits per byte)")
        ax.set_ylabel("New text loss")
        ax.plot(
            *zip(*(data[x] for x in curve)), color=SLATE, marker="o", markersize=3.5, linewidth=1.2
        )
        for k in ["fast", "two", "three", "exact", "two-mix05"]:
            ax.scatter(
                *data[k], color=TEAL, marker="D", s=19, linewidth=0.3, edgecolor="white", zorder=4
            )
    a.set(xlim=(3.47, 4.15), ylim=(3.435, 3.613))
    b.set(xlim=(3.67, 4.10), ylim=(3.4504, 3.4611))
    b.set_yticks([3.451, 3.454, 3.457, 3.46])
    b.yaxis.set_major_formatter(FuncFormatter(lambda x, i: f"{x:.3f}"))
    for k, label, offset in [
        ("mix50", "50% replay", (6, 0)),
        ("replay-30", "30%", (5, 2)),
        ("mix20", "20%", (6, 3)),
        ("plain", "Plain", (-6, 9)),
    ]:
        tag(a, data[k], label, SLATE, offset)
    tag(a, data["fast"], "Sign rule", TEAL, (4, 9))
    tag(b, data["replay-7.5"], "7.5% replay", SLATE, (4, 6))
    tag(b, data["replay-5"], "5%", SLATE, (4, 6))
    tag(b, data["replay-10"], "10%", SLATE, (5, 2))
    tag(b, data["two-mix05"], "Two + 5%", TEAL, (-12, 9))
    tag(b, data["two"], "Two", TEAL, (-5, -4), "right")
    tag(b, data["fast"], "Sign", TEAL, (3, -8))
    tag(b, data["exact"], "Exact", TEAL, (-5, 3), "right")
    tag(b, data["plain"], "Plain", SLATE, (-6, 9))
    save(f, "tradeoff")


def digits():
    f, (a, b) = chart("A    Memory size changes the winner", "B    Even tiny fractions matter")
    data = list(csv.DictReader((OUT / "sensitivity.csv").open()))
    for i, (name, label, color, marker) in enumerate(
        [
            ("fast", "Sign rule", TEAL, "D"),
            ("two", "Two passes", RED, "s"),
            ("replay", "Best replay", SLATE, "o"),
        ]
    ):
        values = [
            min(
                float(r["mean_ce"])
                for r in data
                if r["method"].startswith(name) and r["size"] == str(n)
            )
            for n in [64, 128, 512, 2048]
        ]
        a.plot(range(4), values, color=color, marker=marker, ms=4, linewidth=1.4, label=label)
    a.set_xticks(range(4), ["64", "128", "512", "2,048"])
    a.set_xlabel("Stored examples")
    a.set_ylabel("Mean loss (nats)")
    a.legend(loc="upper right", frameon=False, fontsize=7.5)
    g = {r["method"]: float(r["mean_ce"]) for r in csv.DictReader((OUT / "gate.csv").open())}
    x = [5e-6, 5e-5, 5e-4, 5e-3, 0.05, 7.5]
    y = [g[m] for m in ("0.000005%", "0.00005%", "0.0005%", "0.005%", "all", "7.5%")]
    b.plot(x, y, color=SLATE, marker="o", markersize=4, linewidth=1.4)
    b.set_xscale("log")
    b.set_xticks([1e-5, 1e-3, 0.1, 10], ["0.00001", "0.001", "0.1", "10"])
    b.minorticks_off()
    b.set_ylim(0.302, 0.382)
    b.set_xlabel("Old gradient in mixture (%, log scale)")
    b.set_ylabel("Mean loss (nats)")
    b.axhline(g["plain"], color=RED, lw=1.1, linestyle="--")
    b.axhline(g["fast"], color=TEAL, lw=1.1, linestyle="--")
    tag(b, (9, g["plain"]), "Plain", RED, (0, -9), "right")
    tag(b, (9, g["fast"]), "Sign rule", TEAL, (0, 6), "right")
    tag(b, (7.5, g["7.5%"]), "7.5%", SLATE, (0, 8), "right")
    tag(b, (0.05, g["all"]), "0.05%", SLATE, (-4, 8), "right")
    save(f, "memory")


if __name__ == "__main__":
    language()
    digits()
