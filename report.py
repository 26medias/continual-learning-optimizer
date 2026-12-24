from language import np, json, OUT, SEEDS, STEPS
import csv


def read(follow=False):
    def base(s, d):
        trial = json.loads((OUT / f"run-{s}-{d}.json").read_text())
        if follow:
            trial.update(json.loads((OUT / f"extra-{s}-{d}.json").read_text()))
        return trial

    records = [[base(s, d) for d in [0, 1]] for s in SEEDS]
    states = {}
    for m in records[0][0]:
        scores = np.array(
            [[[r[m]["scores"][str(t)] for t in STEPS] for r in rec] for rec in records]
        )
        audits = np.array([[r[m]["diagnostics"] for r in rec] for rec in records])
        tm = np.array([[r[m]["ms"] for r in rec] for rec in records])
        states[m] = (scores, audits, tm)
    return states


def report(follow=False):
    states = read(follow)
    w = np.random.default_rng(4928).multinomial(
        len(SEEDS), [1 / len(SEEDS)] * len(SEEDS), size=10000
    ) / len(SEEDS)
    names = ["old", "new", "mean"]
    measures = {}
    suffix = "-extra" if follow else ""
    with (OUT / f"means{suffix}.csv").open("w") as f:
        write = csv.writer(f, lineterminator="\n")
        write.writerow(["method", "direction", "step", "old", "new", "mean"])
        for m, (scores, _, _) in states.items():
            v = np.concatenate([scores, scores.mean(axis=-1, keepdims=True)], axis=-1)
            measures[m] = v.mean(1)[:, -1]
            for name, s in zip(["en-fr", "fr-en", "both"], [v[:, 0], v[:, 1], v.mean(1)]):
                for t, vec in zip(STEPS, s.mean(0)):
                    write.writerow([m, name, t, *vec])
    print(" " * 15, "  old    new   mean     avg ms    slope drift    min ref     rel. norm")
    with (OUT / f"diagnostics{suffix}.csv").open("w") as f:
        write = csv.writer(f, lineterminator="\n")
        write.writerow(
            [
                "method",
                "mean_ms",
                "max_relative_slope_drift",
                "min_reference_gain",
                "mean_relative_perturbation",
            ]
        )
        for m, (scores, z, tm) in states.items():
            x = [
                tm[:, :, 4:].mean(),
                np.max(abs(z[..., 0]) / (z[..., 5] * z[..., 6] + 1e-30)),
                z[..., 1].min(),
                (z[..., 4] / z[..., 5]).mean(),
            ]
            print(
                "%15s" % m,
                np.round(measures[m].mean(0), 5),
                "  %.2f       %.2g        %.3g     %.2g" % tuple(x),
            )
            write.writerow([m, *x])
    with (OUT / f"differences{suffix}.csv").open("w") as f:
        write = csv.writer(f, lineterminator="\n")
        write.writerow(["a", "b", "metric", "mean", "lo", "hi"])
        for method in ["fast", "two"] if follow else ["fast"]:
            for k, v in measures.items():
                if k == method:
                    continue
                delta = measures[method] - v
                for name, a, b, c in zip(
                    names, delta.mean(0), *np.percentile(w @ delta, [2.5, 97.5], axis=0)
                ):
                    write.writerow([method, k, name, a, b, c])
                    if name == "mean":
                        print(method, k, round(a, 5), np.round([b, c], 5))


if __name__ == "__main__":
    report("--extra" in __import__("sys").argv)
