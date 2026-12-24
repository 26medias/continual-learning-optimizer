"""Independent checks of the mean-pivot theorem, including exact rational hard cases."""

from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
import torch
from scipy.optimize import linprog
from pivots import pivots


def mass(items):
    return sum(w for x, w in items)


def total(items):
    return sum(w * x for x, w in items)


def mean(items):
    return total(items) / mass(items)


def excess(items, steps):
    # Independent implementation in score space, with exact weights.
    a = mass(items) / 2
    base = total(items) / 2
    value = -base
    for _ in range(steps):
        mu = mean(items)
        high = [(x, w) for x, w in items if x >= mu]
        if mass(high) >= a:
            items = high
        else:
            a -= mass(high)
            value += total(high)
            items = [(x, w) for x, w in items if x < mu]
    return value + a * mean(items)


def optimum(items):
    a = mass(items) / 2
    value = -total(items) / 2
    for x, w in sorted(items, reverse=True):
        take = min(a, w)
        value += take * x
        a -= take
    assert a == 0
    return value


def hard(k):
    # Construct backwards. The first split in forward order keeps the tie at zero.
    assert k >= 2
    m = k - 1
    front = [F(i + 2, i) for i in range(1, m // 2 + 1)]
    ratios = front + [F(1)] * (m % 2) + [1 / x for x in front[::-1]]
    prod = F(1)
    for r in ratios:
        prod *= 1 + r
    assert prod <= 2**k
    eps = 1 / (2 * prod - 1)
    items = [(F(0), eps), (F(1), eps)]
    for r in ratios:
        mu = mean(items)
        target = mu + (1 + F(1, 10 * k)) * (items[-1][0] - mu)
        items.append((target + (target - mu) / r, r * mass(items)))
        assert mean(items) == target and target > items[-2][0]
    assert mass(items) == 1 + eps and mean(items) <= 3
    items.append((-total(items) / (1 - eps), 1 - eps))
    assert mass(items) == 2 and total(items) == 0
    best = optimum(items)
    err = best - excess(items, k)
    assert err == eps / 2 and F(1, 24) <= err * 2**k / best <= 2
    return float(err / best)


def sharp(n):
    d = F(1, n**2)
    items = [(F(1 - n), F(1)), (F(n, 2), F(1)), (d, F(n // 2 - 1)), (1 - d, F(n // 2 - 1))]
    best = optimum(items)
    val = excess(items, 2)
    assert val == n // 2 + F(n // 2 - 1, 2)
    assert F(3, 4) < val / best < F(3, 4) + F(2, n)
    return float(val / best)


def bound(k):
    prod = 0.5 if k == 1 else (1 - 1 / k) ** (k - 1) / k
    return min(prod, 2.0 ** (1 - k))


def check():
    rng = np.random.default_rng(12893)
    worst = np.zeros(12)
    drift = 0.0
    count = 0
    for n in [1, 2, 3, 8, 27, 64, 128, 256]:
        for j in range(60):
            p, c = rng.normal(size=(2, n))
            if j < 16:
                p, c = rng.integers(-3, 4, size=(2, n)).astype(float)
            if j == 0:
                p *= 0
            if j == 1:
                c = 3 * p
            if j >= 45:
                p *= 10 ** rng.uniform(-3, 3, size=n)
            lp = linprog(-c, A_eq=p[None], b_eq=[0.0], bounds=(-1.0, 1.0), method="highs")
            assert lp.success
            best = -lp.fun
            last = 0.0
            for k in range(1, len(worst) + 1):
                z = pivots(torch.tensor(p), torch.tensor(c), k).numpy()
                actual = z @ c
                drift = max(drift, abs(z @ p))
                assert abs(z @ p) < 1e-8 and abs(z).max() <= 1 + 1e-12
                assert last - 1e-8 <= actual <= best + 1e-8
                assert actual >= (1 - bound(k)) * best - 1e-8
                if best > 1e-7:
                    worst[k - 1] = max(worst[k - 1], (best - actual) / best)
                last = actual
            count += 1
    results = dict(
        independent_LPs=count,
        max_abs_drift=drift,
        worst_relative_error_by_pass=worst.tolist(),
        two_pass_gain={n: sharp(n) for n in (8, 32, 128, 512, 2048, 8192, 65536)},
        rational_relative_error={k: hard(k) for k in range(2, 65)},
    )
    Path("results/pivots.json").write_text(json.dumps(results, indent=2) + "\n")
    print(count, drift, worst, results["two_pass_gain"])
    print("Scaled error at k=64:", results["rational_relative_error"][64] * 2**64)


if __name__ == "__main__":
    check()
