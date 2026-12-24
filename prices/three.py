"""Three adaptive prices. Only a dual value and a quota bit are needed.

The first two queries use a bit, the last only a value. Prices passed to
ask are raw. All computations use rational arithmetic. This script certifies
the printed fractions on an entire continuum of first replies.
"""

from fractions import Fraction as F
from math import isqrt
from typing import NamedTuple
from pathlib import Path


# B = (1-alpha)/alpha, normalized second price, trial value, two obstruction
# heights. None means choose H=t. Decimals are exact rationals, not floats.
PARTS = (
    (1, ".478982124246", ".949012607", ".77091266", ".83869785"),
    (3, ".319091611891", ".902486586", ".71992982", ".46399799"),
    (9, ".151897796380", ".824064335", ".65473730", None),
    (99, ".033335694053", ".551918555", ".47886923", None),
    (9999, ".002707618136", ".192389735", ".48900930", None),
    (999999, ".000256120847", ".062492757", ".49619076", None),
)
TOL = F(1, 50_000_000)
TABLE = {B: (F(t), F(r) - TOL, F(r) + TOL, F(a), F(b or t)) for B, t, r, a, b in PARTS}


def peak(Q, X, r, low, high):
    """Enclose max (X+h)(Q-h/r)/(Q-h) for low <= h <= high."""
    p = Q + X
    assert p >= 0 and 0 < low <= high <= r * Q and 0 < r < 1

    def g(y):
        return (X + y) * (r * Q - y) / ((Q - y) * r)

    d = (1 - r) * Q * p
    if (Q - low) ** 2 <= d:
        return (g(low),) * 2
    if (Q - high) ** 2 >= d:
        return (g(high),) * 2
    k = 1 << 72
    root = F(isqrt(int(k * k * d)), k)
    value = (p + (1 - r) * Q - 2 * root) / r
    return value - 2 / (k * r), value


class Window(NamedTuple):
    # Any price in [left,right] works for the entire reply interval.
    left: F
    right: F
    # On a singleton interval only, this lower-bounds the true signed gap.
    obstruction: F


def window(B, t, r, negative, lo, hi):
    """Safe last prices for H in [lo,hi]. None if already guaranteed.

    negative selects the right cell [t,infinity), positive the cell [0,t].
    Partial intervals may yield an empty window even if every H has a good
    price. Subdivide to resolve. See the proof in information.tex.
    """
    if negative:
        low, high = t / (1 - lo + t), r * hi
        if low >= high:
            return None
        z, w = peak(hi, -t, r, low, high)
        edge = min(low / r, t + (1 - r) * lo * (1 + t / (1 - lo)))
        return Window(t + w, edge, t + z - edge)
    low, high = (1 + B * (lo - t)) / (1 + B), r * min(F(1), hi)
    if low >= high:
        return None
    a, b = peak(1, t - lo, r, low, high)
    z, w = peak(hi, B * t - 1, r, low, high)
    return Window(b, t - w / B, a + z / B - t)


def certify(B, t, r, negative):
    """Prove coverage of every admissible H, without sampling the interval."""
    stack = [(max(t, 1 - B * t), F(1) if negative else 1 + t)]
    count = 0
    while stack:
        lo, hi = stack.pop()
        w = window(B, t, r, negative, lo, hi)
        if w is None or w.left <= w.right:
            count += 1
            continue
        assert hi - lo > F(1, 10**20), (B, t, r, negative, lo, hi)
        mid = (lo + hi) / 2
        stack.extend(((lo, mid), (mid, hi)))
    return count


def check_table():
    paper = Path(__file__).with_name("information.tex").read_text()
    total = 0
    for B, (t, lower, upper, h1, h2) in TABLE.items():
        quota = {9999: r"$10^{-4}$", 999999: r"$10^{-6}$"}.get(B, f"$1/{B + 1}$")
        _, price, r0, hr, hl = next(row for row in PARTS if row[0] == B)
        assert paper.count(" & ".join([quota, price, r0, hr, hl or "$t$"])) == 1
        assert 0 < t < 1 and 0 < lower < upper < 1
        assert round(10**6 * lower) == round(10**6 * upper)
        count = 0
        for negative, H in [(True, h1), (False, h2)]:
            assert max(t, 1 - B * t) <= H < (1 if negative else 1 + t)
            w = window(B, t, upper, negative, H, H)
            assert w is not None and w.obstruction > 0
            count += certify(B, t, lower, negative)
        total += count
        print(B, t, lower, upper, count, flush=True)
    assert f"{total:,} accepted intervals" in paper


def compact_reply(rows, quota, mean, price):
    """Simulate a worker with one aggregate value and one quota comparison."""
    return (
        quota * (price - mean) + sum(w * max(0, v - price) for w, v in rows),
        sum(w for w, v in rows if v >= price) > quota,
    )


def estimate(W, T, A, ask):
    """Certified lower estimate of extra value. T is the raw weighted sum.

    ask(price, need_bit) returns (dual value above baseline, tail mass > A).
    The second component can be None if need_bit is False. Supports exactly
    the quota fractions in TABLE and their complements.
    """
    W, T, A = map(F, (W, T, A))
    assert 0 < A < W
    B = W / min(A, W - A) - 1
    t, r, *_ = TABLE[B]
    mean = T / W
    P, go_right = ask(mean, True)
    if P == 0:
        return F(0)
    P = F(P)
    scale = P / A if go_right else -P / (W - A)
    value, bit = ask(mean + scale * t, True)
    H = value / P
    negative = bit if go_right else not bit
    assert max(t, 1 - B * t) <= H <= (1 if negative else 1 + t)
    w = window(B, t, r, negative, H, H)
    U = min(F(1), H)
    if w is None:
        return P * (t / (1 - H + t) if negative else (1 + B * (H - t)) / (1 + B))
    assert w.left <= w.right
    x = (w.left + w.right) / 2
    value, _ = ask(mean + scale * x, False)
    return r * min(P * U, value)


if __name__ == "__main__":
    check_table()
