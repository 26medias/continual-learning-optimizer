"""Stress the endpoint and limiting arguments in the reduced-reply proof.

Build nested cells, fill the innermost two ways, then extend both polygons
back through every earlier cell. Finally recover actual rows and check
the complete aggregate replies even at exact knots.
"""

from fractions import Fraction as F
from random import Random
from typing import NamedTuple

from check import to_items
from selection import opt, query


class State(NamedTuple):
    u: F
    p: F
    a: F
    v: F | None = None
    q: F | None = None
    d: F = F(1)

    def bounds(self):
        return [
            (-self.a, self.p + self.a * self.u),
            (self.d, 0 if self.v is None else self.q - self.d * self.v),
        ]

    def split(self):
        (m, b), (n, c) = self.bounds()
        z = (b - c) / (n - m)
        lower = b + m * z
        upper = self.p if self.v is None else min(self.p, self.q)
        assert self.u < z and (self.v is None or z < self.v) and 0 < lower < upper
        return z, lower, upper


def choose(state, mode, rng):
    """Use either or both interior contacts, sometimes with a tight secant."""
    u, p, a, v, q, d = state
    z, L, U = state.split()
    e = (U - L) / rng.randint(3, 8)
    if mode in ("left", "both"):
        s = z - e / a
        h = L + e if rng.randrange(2) else L + e + e * (s - u) / (8 * (z - u))
        A = (p - h) / (s - u)
    else:
        s, h, A = u, p, a
    if mode in ("right", "both"):
        t = z + e / d
        k = L + e
        if rng.randrange(2):
            k += e / 8 if v is None else e * (v - t) / (8 * (v - z))
        D = (q - k) / (v - t) if v is not None else d
    else:
        t, k, D = v, q, d
    child = State(s, h, A, t, k, D)
    assert 0 < A <= a and 0 < D <= d
    child.split()
    return child


def extend(parent, child, lines):
    s, h, A, t, k, D = child
    if t != parent.v:
        slope = (k - h) / (t - s)
        intercept = h - slope * s
        delta = min(F(1, 10**12), D / (2 * (D - slope)))
        lines = [
            ((1 - delta) * m + delta * slope, (1 - delta) * b + delta * intercept)
            for m, b in lines
        ]
        incoming = (1 - delta) * D + delta * slope
        assert 0 < incoming < D
        lines.append((incoming, k - incoming * t))
    lines.append((-A, h + A * s))
    return lines + parent.bounds()


def reply(lines, x):
    height, neg = max((m * x + b, -m) for m, b in lines)
    return height, -neg


def actual(lines, B, delta, R):
    # Combine with max(1,x), then project into a bounded price interval.
    transformed = [(-B, F(0)), (F(1), F(0))]
    for m, b in lines:
        for h, c in [(0, 1), (1, 0)]:
            slope = (1 - delta) * m + delta * h
            intercept = (1 - delta) * b + delta * c
            transformed.append((slope - intercept / R, intercept))
    return to_items(transformed)


def replay(B, modes, rng):
    states = [State(F(0), F(1), B)]
    prices = {F(0)}
    for mode in modes:
        parent = states[-1]
        child = choose(parent, mode, rng)
        states.append(child)
        prices.update([child.u, (parent.u + child.u) / 2])
        if child.v is not None:
            prices.add(child.v)
            prices.add(
                (child.v + parent.v) / 2 if parent.v is not None else child.v + 2
            )
    leaf = states[-1]
    _, L, U = leaf.split()
    low = leaf.bounds()
    high = low + [(F(0), (L + U) / 2)]
    for parent, child in reversed(list(zip(states, states[1:]))):
        low, high = [extend(parent, child, p) for p in [low, high]]
        for lines in (low, high):
            assert reply(lines, parent.u) == (parent.p, -parent.a)
            if parent.v is not None:
                assert reply(lines, parent.v) == (parent.q, parent.d)
    delta = F(1, 10**10)
    R = F(10**12)
    rows = [actual(p, B, delta, R) for p in (low, high)]
    assert opt(rows[0], 1) < opt(rows[1], 1)
    for xs in rows:
        assert sum(w for w, _ in xs) == B + 1
        assert sum(w * v for w, v in xs) == 0
        assert all(-R <= v <= R for _, v in xs)
    for x in prices:
        assert reply(low, x) == reply(high, x)
        y = x / (1 + x / R)
        val, m = reply(low, x)
        b = val - m * x
        # Left derivative of max(1,x) is zero at exactly one.
        slope = (1 - delta) * m + delta * (x > 1)
        c = (1 - delta) * b + delta * (x <= 1)
        expected = (1 - slope + c / R, c)
        assert query(rows[0], y) == query(rows[1], y) == expected
    return len(prices)


if __name__ == "__main__":
    rng = Random(2601)
    total = 0
    for i in range(120):
        modes = ["left"] * (i % 4) + [
            rng.choice(["left", "right", "both"]) for _ in range(6)
        ]
        total += replay(F([1, 3, 99, 9999][i % 4]), modes, rng)
    print("Verified 120 nested pairs with", total, "complete transformed replies.")
