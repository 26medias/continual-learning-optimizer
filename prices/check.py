"""Independent optimal fills, transcript reconstructions and rational checks."""

from fractions import Fraction as F
from itertools import combinations_with_replacement as tuples
from random import Random
from batch import cell, solve, passes
from selection import query, run, opt, selected, below_root


def to_items(lines):
    """Recover the atoms by intersecting an upper envelope of affine pieces."""
    hull = []
    for a, h in sorted(set(lines)):
        while hull:
            c, k, u = hull[-1]
            if a != c:
                x = F(k - h, a - c)
                if u is None or u < x:
                    break
            hull.pop()
        hull.append((a, h, x if hull else None))
    assert hull[0][1] == hull[-1][1] == 0 and hull[-1][0] == 1
    items = [(F(b - a), x) for (a, _, _), (b, _, x) in zip(hull, hull[1:])]
    assert all(w > 0 for w, x in items) and sum(w * x for w, x in items) == 0
    return items


def hard_cell(q, s, t, delta):
    """Produce low and high score lists, with identical answers outside (s,t)."""
    lam = 1 / (1 + q)
    p = max(1 - q * s, min(t, (1 + s) / 2))
    c = (1 - p) / s if s else q
    lines = [(-q - 1, 0), (-q, 1), (-c, 1), (1, 0)]
    if p > t and lam / t > 1 - (1 - lam) * (t - s) / p:
        g = 1 - delta
        lines.append((g, p - g * t))
        h = p
    else:
        h = t
    return to_items(lines), to_items(lines + [(0, min(p, h) * (1 - delta))])


def exercise(items, A, batches, **kwargs):
    W = sum(w for w, x in items)
    T = sum(w * x for w, x in items)
    best = opt(items, A)
    r = run(W, T, A, lambda t: query(items, t), batches, **kwargs)
    assert 0 <= r.lower <= best <= r.upper
    frac = [(w, x, sum(p for p, s in r.mix if selected(s, x))) for w, x in items]
    assert all(0 <= f <= 1 for w, x, f in frac)
    assert sum(w * f for w, x, f in frac) == A
    assert sum(w * x * f for w, x, f in frac) - F(A) * T / W == r.lower
    return r


def check_cells():
    delta = F(1, 10**15)
    n = 0
    for q in map(F, ["1/9", "1/2", "1", "11/10", "2", "3", "5", "9", "37", "9999"]):
        grid = sorted(
            set(
                [F(j, 20) for j in range(21)]
                + [1 / (1 + q), 1 / (1 + 2 * q), min(F(1), 1 / q)]
            )
        )
        for i, s in enumerate(grid[:-1]):
            for t in grid[i + 1 :]:
                v = cell(q, s, t)
                assert passes(q, s, t, v) and not passes(q, s, t, v + delta)
                assert cell(q, 0, 1) <= v <= 1
                assert all(
                    v <= cell(q, s, x) and v <= cell(q, x, t) for x in grid if s < x < t
                )
                low, high = hard_cell(q, s, t, delta)
                posts = [x for x in [-100, -1, *grid, 2, 100] if x <= s or x >= t]
                assert all(query(low, x) == query(high, x) for x in posts)
                a, b = opt(low, 1), opt(high, 1)
                assert v <= a / b <= v + 10 * delta, (q, s, t, v, a / b)
                assert query(low, 0) == (q + 1, 1)
                n += 1
    print("indistinguishable cell pairs", n, flush=True)


def check_lists():
    n = 0
    for seq in tuples([-4, -1, 0, 1, 3, 10], 5):
        for weights in [[1] * 5, [7, 1, 3, 2, 5]]:
            items = list(zip(weights, seq))
            W = sum(weights)
            for alpha in [F(1, 100), F(1, 4), F(1, 2), F(3, 4), F(99, 100)]:
                A = alpha * W
                r = exercise(items, A, [], grid=[F(1, 20), F(1, 7), F(1, 3), F(4, 5)])
                q = 1 / min(alpha, 1 - alpha) - 1
                xs = list(map(F, [0, "1/20", "1/7", "1/3", "4/5", 1]))
                assert r.lower >= r.upper * min(
                    cell(q, s, t) for s, t in zip(xs, xs[1:])
                )
                n += 1
    print("finite lists with ties, shifts and both orientations", n, flush=True)


def check_rounds():
    rng = Random(7192)
    n = 0
    for _ in range(450):
        items = [
            (
                F(rng.randint(1, 500), rng.randint(1, 20)),
                F(rng.randint(-50, 50)) * 10 ** rng.randrange(7),
            )
            for i in range(rng.randint(2, 24))
        ]
        W = sum(w for w, x in items)
        a = F(1, rng.choice([2, 3, 5, 25, 100, 10000, 10**10]))
        A = W * rng.choice([a, 1 - a])
        for method, bs in [
            ("uniform", [1] * 6),
            ("sharp", [1] * 6),
            ("uniform", [4, 3, 7]),
            ("sharp", [2, 3, 1, 2]),
            ("kelley", [1] * 5),
        ]:
            res = exercise(items, A, bs, method=method)
            assert res.lower >= a * res.upper
            assert all(len(xs) <= b for xs, b in zip(res.queries, [1] + bs))
            if method == "uniform":
                v = a
                for b in bs:
                    if v <= F(1, 2 ** (b + 1)):
                        v = below_root(v, b + 1)
                    elif b == 1:
                        v = min(below_root(v, 2), (1 + 2 * v) / 3)
                    else:
                        # The local test below uses actual incoming ratios.
                        break
                if b == 1:
                    assert res.lower >= (v - F(1, 10**15)) * res.upper
                else:
                    last = exercise(items, A, [])
                    for i, b in enumerate(bs):
                        nxt = exercise(items, A, bs[: i + 1], method="uniform")
                        if last.upper:
                            w = last.lower / last.upper
                            target = (
                                below_root(w, b + 1)
                                if w <= F(1, 2 ** (b + 1))
                                else below_root(w, (b + 1) // 2)
                            )
                            assert nxt.lower >= (target - F(1, 10**15)) * nxt.upper, (
                                b,
                                float(w),
                                float(target),
                                float(nxt.lower / nxt.upper),
                                items,
                                A,
                                last,
                                nxt,
                            )
                        last = nxt
            n += 1
        previous = exercise(items, A, [])
        schedule = [1, 2, 5, 3]
        for i, b in enumerate(schedule):
            trial = exercise(items, A, schedule[: i + 1], method="precision")
            assert (b + 1) * (
                trial.upper - trial.lower
            ) <= previous.upper - previous.lower
            previous = trial
    print("additive contractions checked", 450 * len(schedule), flush=True)
    print("adaptive schedules and direct primal fills", n, flush=True)


def check_closed():
    for j in [2, 3, 4, 5, 9, 10, 100, 10**6, 10**12]:
        a = F(1, j)
        left, h, xs = solve(a, 1, 40)
        if j >= 4:
            root = below_root(a, 2)
            assert left <= 2 * root - a + F(1, 2**68) and h >= 2 * root - a
        else:
            # root of (1-t)^2=(1-alpha)t(1+t)^2
            low, high = F(0), F(1)
            for i in range(100):
                t = (low + high) / 2
                if (1 - t) ** 2 < (1 - a) * t * (1 + t) ** 2:
                    high = t
                else:
                    low = t
            assert left <= 4 * low / (1 + low) ** 2 and h >= 4 * high / (1 + high) ** 2
    print("two-query closed forms", 9, flush=True)


if __name__ == "__main__":
    check_closed()
    check_cells()
    check_lists()
    check_rounds()
