"""Optional out-of-range check via exhaustive rational certificates and numerical proposals."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from fractions import Fraction as Q
from pathlib import Path
import sys
from multiprocessing import Pool
import csv
from solve import bounds

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "chord"))
from core import words, tangent, evaluate  # noqa: E402
import numpy as np  # noqa: E402
from scipy.optimize import minimize, root  # noqa: E402
from find import candidate  # noqa: E402
from refine import polish  # noqa: E402
from verify import construct, forward  # noqa: E402


def retry(word):
    # Log coordinates with explicit budget constraints give another proposal
    # when L-BFGS-B stops too early. The exact checks are unchanged.
    n = len(word)
    i = word.count("H")
    ids = np.arange(n)
    G = np.asarray([ids < i, ids >= i], float)
    for tilt in (1e-5, 1e-4, 1e-3):

        def fun(z):
            x = np.exp(z)
            f, g = evaluate(word, x.tolist())
            return np.log(f) + tilt * z.sum(), x * np.array(g) / f + tilt

        solver = minimize(
            fun,
            np.log(np.ones(n) / n),
            jac=True,
            method="SLSQP",
            constraints={
                "type": "ineq",
                "fun": lambda z: 1 - G @ np.exp(z),
                "jac": lambda z: -G * np.exp(z),
            },
            options={"maxiter": 500, "ftol": 1e-13},
        )
        vals = [Q(str(v)) * Q(999999999, 10**9) for v in np.exp(solver.x)]
        if min(vals) > 0 and max(evaluate(word, vals)[1]) <= 0:
            return vals
    raise ArithmeticError(word)


def second_fit(word, x):
    # Active high budget, free low mass. Solve equal high derivatives and
    # zero low derivative without using the trigonometric formula.
    def fill(z):
        return [*z[:-1], 1 - sum(z[:-1]), z[-1]]

    def residual(z):
        val, g = evaluate(word, fill(z.tolist()))
        return [(x - g[-2]) / val for x in g[:-2]] + [g[-1] / val]

    fit = root(residual, [float(t) for t in x[:-2] + x[-1:]], tol=1e-13)
    z = fill([Q(str(t)) for t in fit.x])
    for b in (0, 1, 10, 100, 1000):
        v = z[:-1] + [z[-1] * (1 - Q(b, 10**15))]
        if max(evaluate(word, v)[1]) <= 0:
            return v
    raise ArithmeticError("second")


def check(word):
    try:
        x = candidate(word)
    except ValueError:
        x = retry(word)
    k = len(word)
    if word == "H" * (k - 2) + "LL":
        x = polish(word, x)
    if word == "H" * (k - 1) + "L":
        x = second_fit(word, x)
    cut = word.count("H")
    assert len(x) == k and min(x) > 0 and max(sum(x[:cut]), sum(x[cut:])) <= 1
    return word, tangent(word, x), x


def runner(k):
    # Alternating arctan bounds and cosine series, with positive lower arguments.
    def atan(q, n):
        return sum((-1) ** i * q ** (2 * i + 1) / (2 * i + 1) for i in range(n))

    def cos(x, n):
        t = s = Q(1)
        for j in range(1, n):
            t *= -x * x / ((2 * j) * (2 * j - 1))
            s += t
        return s

    pi_lower = 16 * atan(Q(1, 5), 32) - 4 * atan(Q(1, 239), 33)
    pi_upper = 16 * atan(Q(1, 5), 33) - 4 * atan(Q(1, 239), 32)
    n = k + 2

    def power(v):
        # Quantization outward is performed before taking a large power.
        return v**n

    den = 10**38
    return (
        power(Q((2 * cos(pi_upper / n, 14) * den) // 1, den)),
        power(Q(-((-2 * cos(pi_lower / n, 15) * den) // 1), den)),
    )


def challenge(pool, k):
    best, second = "H" * (k - 2) + "LL", "H" * (k - 1) + "L"
    rest = None
    count = 0
    pairs = {}
    for word, lb, x in pool.imap_unordered(check, words(k), chunksize=16):
        count += 1
        if word in (best, second):
            path, gap, initial = forward(construct(word, x), Q(1), k)
            assert path == word and gap == 1
            pairs[word] = (lb, initial)
        else:
            rest = min(rest or (lb, word), (lb, word))
    assert count == 2 ** (k - 1)
    assert pairs[best][1] < pairs[second][0] <= pairs[second][1] < rest[0]
    (a, b), (c, d) = bounds(k)
    for word, lo, hi in [(best, Q(d, c), Q(b, a)), (second, *runner(k))]:
        lb, ub = pairs[word]
        assert lb <= lo <= hi <= ub
        assert (ub - lb) / lb < Q(1, 10**10)
    row = [
        k,
        count,
        best,
        second,
        rest[1],
        *["%.12f" % float(x) for x in [*pairs[best], *pairs[second], rest[0]]],
    ]
    print(*row, flush=True)
    return row


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    with Pool(6) as pool:
        rows = [challenge(pool, k) for k in (13, 14)]
    with (ROOT / "challenge.csv").open("w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "depth",
                "count",
                "best",
                "second",
                "weakest_other_certificate",
                "best_lb_display",
                "best_ub_display",
                "second_lb_display",
                "second_ub_display",
                "rest_lb_display",
            ]
        )
        writer.writerows(rows)
