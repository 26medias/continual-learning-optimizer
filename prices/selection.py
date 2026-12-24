"""Reference fractional selection by aggregate prices, using fractions throughout.

Weights and scores are pairs (weight, score). Callers provide totals W and T.
A certificate is executable as a mixture of two threshold rules.
"""

from fractions import Fraction as F
from typing import NamedTuple
from precision import residual_grid


class Line(NamedTuple):
    slope: F
    intercept: F
    price: object  # original price, or "all" or "none"


class Result(NamedTuple):
    lower: F
    upper: F
    mix: tuple  # (mixture weight, threshold rule) pairs
    queries: tuple


def selected(rule, x):
    return rule == "all" or (rule != "none" and x >= rule)


def query(items, x):
    w = y = F(0)
    for a, s in items:
        if s >= x:
            w += a
            y += a * s
    return w, y


def opt(items, quota):
    """Independent direct greedy fill above the proportional baseline."""
    w = sum(a for a, s in items)
    v = sum(a * s for a, s in items)
    rem, gain = F(quota), -F(quota) * v / w
    for a, s in sorted(items, key=lambda z: -z[1]):
        take = min(rem, a)
        gain += s * take
        rem -= take
    assert rem == 0
    return gain


def envelope(lines):
    """Enumerate pairs. Small budgets only. Returns value and an actual mixture."""
    best, mix = F(-1), ()
    for line in lines:
        if line.slope == 0 and line.intercept > best:
            best, mix = line.intercept, ((F(1), line.price),)
        if line.slope >= 0:
            continue
        for r in lines:
            if r.slope <= 0:
                continue
            u = r.slope / (r.slope - line.slope)
            v = u * line.intercept + (1 - u) * r.intercept
            if v > best:
                best, mix = v, ((u, line.price), (1 - u, r.price))
    return best, mix


def below_root(y, degree, bits=70):
    """Dyadic lower approximation of a positive root in [0,1]."""
    assert 0 < y <= 1 and degree >= 1
    scale = 1 << (
        bits + max(0, y.denominator.bit_length() - y.numerator.bit_length()) // degree
    )
    lo, r = 0, scale + 1
    a = y.numerator * scale**degree
    while r - lo > 1:
        mid = (lo + r) // 2
        if mid**degree * y.denominator <= a:
            lo = mid
        else:
            r = mid
    return F(lo, scale)


def run(W, T, quota, ask, batches, grid=None, method="sharp"):
    """Post mean, then batches. 'grid' is a normalized single batch excluding 0,1.

    'sharp' uses the small-quota law until the first opposing contact.
    'uniform' uses geometric spacing and an accuracy phase. 'kelley' queries
    the current model minimum. "precision" contracts the additive gap. Only prices and totals enter decisions.
    """
    W, T, A = map(F, (W, T, quota))
    assert 0 < A < W and method in ("sharp", "uniform", "kelley", "precision")
    mu = T / W
    supports = [Line(A - W, F(0), "all"), Line(A, F(0), "none")]
    log = []
    upper = None

    def post(xs):
        nonlocal upper
        # Compute the entire list before receiving any answer in this batch.
        prices = tuple(mu + x for x in xs)
        log.append(prices)
        for x in prices:
            m, v = map(F, ask(x))
            g, h = A - m, v - mu * m
            supports.append(Line(g, h, x))
            y = h + g * (x - mu)
            upper = y if upper is None else min(y, upper)

    post([F(0)])
    if grid is not None and upper and supports[-1].slope:
        scale = upper / A if supports[-1].slope < 0 else -upper / (W - A)
        post([scale * t for t in grid])
    free = method == "sharp"
    for j, b in enumerate(batches):
        assert b > 0
        L, mix = envelope(supports)
        if L == upper:
            break
        # Choose the tightest pair, including when several pairs attain L.
        neg = max(
            (line for line in supports if line.slope < 0),
            key=lambda line: line.price if line.price != "all" else -float("inf"),
        )
        pos = min(
            (line for line in supports if line.slope > 0),
            key=lambda line: line.price if line.price != "none" else float("inf"),
        )
        z = (neg.intercept - pos.intercept) / (pos.slope - neg.slope)
        assert neg.intercept + z * neg.slope == L
        if method == "precision":
            post(residual_grid(z, -neg.slope, pos.slope, upper - L, b))
            continue
        if method == "kelley":
            assert b == 1
            post([z])
            continue
        # Right is the shallower arm unless in the initial one-sided phase.
        if pos.price != "none" and neg.price != "all":
            free = False
        orientation = 1 if -neg.slope >= pos.slope else -1
        if free:
            orientation = 1 if pos.price == "none" else -1
        right = pos.slope if orientation == 1 else neg.slope
        w = L / upper
        power = 4 ** (len(batches) - j) if free else 1
        if power * w <= F(1, 2 ** (b + 1)):
            # Geometric heights w/rho, ..., w/rho^b. Keep each inside [w,1].
            rho = below_root(power * w, b + 1)
            heights = [min(F(1), w / rho**i) for i in range(1, b + 1)]
            post([z + (v * upper - L) / right for v in heights])
        elif b < 3:
            free = False
            right = pos.slope if -neg.slope >= pos.slope else neg.slope
            v = min(below_root(w, 2), (1 + 2 * w) / 3)
            post([z + (max(w, v) * upper - L) / right])
        else:
            free = False
            n = (b + 1) // 2
            rho = below_root(w, n)
            post(
                [z]
                + [
                    z + (min(upper, L / rho**i) - L) / s
                    for s in (neg.slope, pos.slope)
                    for i in range(1, n)
                ]
            )
    L, mix = envelope(supports)
    return Result(L, upper, mix, tuple(log))
