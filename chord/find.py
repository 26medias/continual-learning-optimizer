"""Search for rational witnesses. SciPy floats propose, the standalone checker decides."""

import numpy as np
from scipy.optimize import minimize
from core import words, groups, evaluate, tangent
from fractions import Fraction as F
import json
import sys


def fit(word, bias=0.0, caps=(1, 1)):
    marks = [slice(g[0], g[-1] + 1) for g in groups(word) if g]

    def state(z):
        x = np.exp(z)
        for g in marks:
            scale = x[g.start]
            x[g.start] = 1.0
            x[g] *= (caps[0] if g.stop <= word.count("H") else caps[1]) * scale / x[g].sum()
        return x

    def fun(z):
        x = state(z)
        f, grad = evaluate(word, x.tolist(), caps)
        h = x * np.array(grad) / f + bias
        for g in marks:
            s = h[g].sum()
            h[g] -= s * x[g] / x[g].sum()
            h[g.start] = s
        return np.log(f) + bias * np.log(x).sum(), h

    bounds = [(-40.0, 40.0)] * len(word)
    for g in marks:
        bounds[g.start] = (-40.0, 0.0)
    res = minimize(
        fun,
        np.zeros(len(word)),
        method="L-BFGS-B",
        jac=True,
        bounds=bounds,
        options={"ftol": 1e-15, "gtol": 1e-12, "maxiter": 500},
    )
    return state(res.x)


def candidate(word, caps=(1, 1)):
    # A tiny tilt in log space moves slack coordinates toward strictly
    # negative derivatives. Exact checks below may reject any proposal.
    n = 10**14
    for tilt in [0.0, 1e-6, 1e-5, 1e-4]:
        masses = fit(word, tilt, caps)
        x = [F(max(1, int(t * n)), n) for t in masses]
        for cap, group in zip(caps, groups(word)):
            if group:
                diff = sum(x[i] for i in group) - cap
                if diff > 0:
                    x[group[0]] -= diff
        if max(evaluate(word, x, caps)[1]) <= 0 and min(x) > 0:
            return x
    raise ValueError(word)


def generate(k):
    data = {}
    for depth in range(1, k + 1):
        opts = []
        for w in words(depth):
            x = candidate(w)
            value = evaluate(w, x)[0]
            lb = tangent(w, x)
            opts.append((lb, value, w, x))
        lower, upper, who, x = min(opts)
        print(depth, who, float(lower), float(upper), float(1 / lower - 1 / upper), flush=True)
        data.update({w: [str(t) for t in x] for lb, ub, w, x in opts})
        with open("chord/witnesses.json", "w") as out:
            json.dump(data, out, separators=(",", ":"))
            out.write("\n")


if __name__ == "__main__":
    generate(int(sys.argv[1]))
