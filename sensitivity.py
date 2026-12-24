"""Repeat the digit comparison with varying amounts of memory and finer replay."""

import csv
import json
import sys
from vision import prepared, evaluate, trial, torch, np, OUT

SEEDS = range(6201, 6209)
SIZES = [64, 128, 512, 2048]
RATES = [0.05, 0.1, 0.25, 0.5, 1, 2, 3, 5, 7.5, 10, 20, 30, 50]
METHODS = ["plain", "fast", "two"] + [f"replay-{p}" for p in RATES]


def run():
    torch.set_num_threads(4)
    torch.backends.cuda.matmul.allow_tf32 = False
    results = []
    for seed, side, net, base, old, new, y, inputs, rng in prepared(SEEDS):
        if side == 0:
            pair = []
        memory = rng.permutation(len(y))[: max(SIZES)]
        ni = torch.as_tensor(rng.integers(len(y), size=(96, 64)), device=y.device)
        banks = {}
        for size in SIZES:
            scores = {}
            oi = np.stack([rng.choice(memory[:size], 64, replace=False) for _ in range(96)])
            oi = torch.as_tensor(oi, device=y.device)
            for method in rng.permutation(METHODS):
                net.load_state_dict(base)
                trial(net, str(method), old, new, y, ni, oi)
                scores[str(method)] = evaluate(net, *inputs)
            banks[str(size)] = scores
        assert len({tuple(v["plain"]) for v in banks.values()}) == 1
        pair.append(banks)
        print(seed, side, flush=True)
        if side == 1:
            results.append(pair)
    (OUT / "sensitivity.json").write_text(json.dumps(results, indent=1, allow_nan=False) + "\n")


def report():
    data = json.loads((OUT / "sensitivity.json").read_text())
    fields = ["old_ce", "new_ce", "mean_ce", "old_accuracy", "new_accuracy", "mean_accuracy"]
    with (OUT / "sensitivity.csv").open("w") as f:
        write = csv.writer(f, lineterminator="\n")
        write.writerow(["size", "method", *fields, "seeds_beating_fast", "seeds_beating_two"])
        for size in SIZES:
            results = {}
            for m in METHODS:
                x = np.array([[r[str(size)][m] for r in pair] for pair in data]).mean(1)
                a, b, c, d = x.T
                results[m] = np.stack([a, c, (a + c) / 2, b, d, (b + d) / 2], axis=1)
            for m, y in results.items():
                wins = [(y[:, 2] < results[other][:, 2]).sum() for other in ["fast", "two"]]
                write.writerow([size, m, *y.mean(0), *wins])
            print(size, sorted((round(y.mean(0)[2], 6), m) for m, y in results.items()))


if __name__ == "__main__":
    if "--report" not in sys.argv:
        run()
    report()
