"""Optional numerical polishing of the lowest certified pattern at each depth."""

import json
from fractions import Fraction as F
from scipy.optimize import root
from pathlib import Path
from core import groups, evaluate, tangent


def polish(w, initial):
    # Top patterns from depths 4 through 12 have two active budget constraints.
    # Verify feasibility and improve only when the lower certificate is stronger.
    g1, g2 = groups(w)
    if not g1 or not g2:
        return initial
    free = g1[:-1] + g2[:-1]

    def fill(x):
        y = [1] * len(w)
        for i, z in zip(free, x):
            y[i] = z
        for group in [g1, g2]:
            y[group[-1]] = 1 - sum(y[i] for i in group[:-1])
        return y

    def diff(x):
        y = fill(x.tolist())
        f, g = evaluate(w, y)
        return [(g[i] - g[group[-1]]) / f for group in [g1, g2] for i in group[:-1]]

    solution = root(diff, [float(initial[i]) for i in free], tol=1e-12)
    exact = fill([F(str(v)) for v in solution.x])
    if (
        min(exact) > 0
        and max(evaluate(w, exact)[1]) <= 0
        and tangent(w, exact) > tangent(w, initial)
    ):
        return exact
    return initial


if __name__ == "__main__":
    filename = Path(__file__).with_name("witnesses.json")
    data = json.loads(filename.read_text())
    for k in range(4, 13):
        word = min(
            (s for s in data if len(s) == k),
            key=lambda s: evaluate(s, [float(t) for t in map(F, data[s])])[0],
        )
        x = polish(word, list(map(F, data[word])))
        data[word] = list(map(str, x))
        print(k, word, float(1 / tangent(word, x) - 1 / evaluate(word, x)[0]))
    filename.write_text(json.dumps(data, separators=(",", ":")) + "\n")
