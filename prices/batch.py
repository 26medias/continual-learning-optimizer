"""One mean query, then one simultaneous batch. Exact rational certificates."""

from fractions import Fraction as F


def cell(q, s, t):
    """Sharp conditional ratio in a sign-change cell. Use rational arguments."""
    q, s, t = map(F, (q, s, t))
    assert q > 0 and 0 <= s <= t <= 1
    if s == t:
        return F(1)
    lam = 1 / (1 + q)
    p = max(1 - q * s, min(t, (1 + s) / 2))
    if p > t or s == 0:
        return min(lam / t, 1 - (1 - lam) * (t - s) / p)
    return s / (p * (1 - p + s))


def passes(q, s, t, rho):
    """Return whether the pair of prices certifies rho, without forming ratios."""
    if s == t:
        return True
    d = 1 - q * s
    if d > t or s == 0:
        return rho * t * (1 + q) <= 1 and (1 - rho) * d * (1 + q) >= q * (t - s)
    p = max(d, min(t, (1 + s) / 2))
    return s >= rho * p * (1 - p + s)


def reach(q, count, rho, bits, outward):
    """Round each farthest reachable point down (feasible) or up (necessary)."""
    scale = 1 << bits
    points = [F(0)]
    for _ in range(count):
        s = points[-1]
        if passes(q, s, F(1), rho):
            return points + [F(1)]
        lo, hi = int(s * scale), scale
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if passes(q, s, F(mid, scale), rho):
                lo = mid
            else:
                hi = mid
        points.append(F(hi if outward else lo, scale))
    if passes(q, points[-1], F(1), rho):
        points.append(F(1))
    return points


def solve(alpha, count, bits=44):
    """Return lower bound, upper bound and a grid achieving the lower bound.

    Include zero and the virtual endpoint one. 'count' excludes the mean.
    No real root routines are needed. A stalled grid is refined automatically.
    """
    alpha = F(alpha)
    assert 0 < alpha <= F(1, 2) and count >= 0
    q = 1 / alpha - 1
    lo, hi = alpha, F(1)
    best = [F(0), F(1)]
    grid = bits + alpha.denominator.bit_length() + 8
    for _ in range(bits):
        mid = (lo + hi) / 2
        # A strict test on either side of mid avoids undecidable equality.
        slack = (hi - lo) / 64
        while True:
            points = reach(q, count, mid - slack, grid, False)
            if points[-1] == 1:
                lo, best = mid - slack, points
                break
            if reach(q, count, mid + slack, grid, True)[-1] < 1:
                hi = mid + slack
                break
            grid *= 2
    assert min(cell(q, s, t) for s, t in zip(best, best[1:])) >= lo
    return lo, hi, best


if __name__ == "__main__":
    from pathlib import Path

    rows = []
    for a in [F(1, 2), F(1, 4), F(1, 100), F(1, 10**6), F(1, 10**12)]:
        row = []
        for b in [1, 2, 4, 8]:
            left, h, xs = solve(a, b, 38)
            assert h - left < F(1, 10**10)
            digits = round(10**6 * left)
            assert digits == round(10**6 * h)
            row.append(f".{digits:06d}")
            print(
                f"{str(a):>16} {b:2}  {float(left):.10f}  {float(h):.10f}", flush=True
            )
        rows.append(" & ".join(row))
    paper = Path(__file__).with_name("prices.tex").read_text(encoding="utf8")
    assert all(paper.count(row) == 1 for row in rows)
    print("verified 20 rounded entries of Table 1")
