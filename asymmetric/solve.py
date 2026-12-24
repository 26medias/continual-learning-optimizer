"""Bounds for worst relative Chord error at any rational quota. Python standard library."""

from fractions import Fraction as Q
from functools import lru_cache


def minors(n, p, q):
    """Scaled D_{n-1} and D_n at c=p/q on the positive branch."""
    a, b, pq = 1, q, p * q
    for _ in range(2, n + 1):
        a, b = b, q * b - pq * a
        if b <= 0:
            return None
    return a, b


def parameter(n, x, bits):
    # Bisect D_n(c) = 1/x on the positive branch. D_n decreases from 1 to 0.
    q = 1 << bits
    scale = q**n
    num, den = x.numerator, x.denominator
    target = scale * den
    lo, hi = 0, q
    while hi - lo > 1:
        mid = (lo + hi) // 2
        pair = minors(n, mid, q)
        if pair and pair[1] * num > target:
            lo = mid
        else:
            hi = mid
    return lo, hi, q


@lru_cache(maxsize=4096)
def run(n, x, bits):
    """Enclose G_n(x), then its negative log elasticity. All endpoints are rational."""
    x = Q(x)
    if n == 1:
        return Q(1), Q(1), Q(0), Q(0)
    if n < 1 or x <= 1:
        raise ValueError("A nonempty list requires x > 1")
    if n == 2:
        return x / (x - 1), x / (x - 1), 1 / (x - 1), 1 / (x - 1)
    lo, hi, q = parameter(n, x, bits)

    def at(p, up):
        m = minors(n, p, q)
        if not m or p == 0:
            raise ArithmeticError("Increase precision for run endpoint")
        a, b = m

        def rounded(u, v):
            # Outward rounding to a fixed denominator before combining run bounds.
            return Q(-(-u * q // v) if up else u * q // v, q)

        return rounded(a * a, (p * q) ** (n - 1)), rounded(b, p * a)

    su, eu = at(lo, True)
    sl, el = at(hi, False)
    if not (0 < sl <= su and 0 <= el <= eu):
        raise ArithmeticError("Inconsistent bounds")
    return sl, su, el, eu


def mixed(h, ell, T, bits):
    """For H^h L^ell return inverse bounds and a feasible b."""
    if h == ell == 1:
        return Q(4), Q(4), Q(1)

    def sample(b):
        lower, u, e, f = run(h + 1, 1 + 1 / b, bits)
        m, n, g, j = run(ell, T / (1 + b), bits)
        # Sign of d log F / d log b after multiplying by positive factors.
        low = e * (1 + b / n) + b * g - 1 - b
        high = f * (1 + b / m) + b * j - 1 - b
        return low, high, lower, u, m, n

    # The right endpoint is either the domain boundary or has nonnegative derivative.
    left, right = Q(0), Q(1)
    for _ in range(bits - 16):
        b = (left + right) / 2
        low, high, *_ = sample(b)
        if high < 0:
            left = b
        elif low > 0:
            right = b
        else:
            # A root can coincide with the grid. Confirm the sides explicitly.
            gap = Q(1, 2 ** (bits - 16))
            a, c = max(left, b - gap), min(right, b + gap)
            if a > 0 and sample(a)[1] < 0 and (c == right or sample(c)[0] > 0):
                left, right = a, c
                break
            raise ArithmeticError("Increase precision to separate derivative signs")
    if left <= 0:
        raise ArithmeticError("Increase precision for a tiny initial mass")
    _, _, lower, u, m, n = sample(left)
    # Both run costs increase with b. Only the divisor is evaluated on the right.
    return lower * (1 + m / right), u * (1 + n / left), left


def solve(k, quota, digits=12):
    """Return lower/upper remaining fraction, possible high-run lengths, and all bounds.

    Quotas above one half are reflected, including the meaning of high and low.
    An early rejection leaves the corresponding upper inverse bound as None.
    """
    if k < 1 or digits < 1 or not 0 < quota < 1:
        raise ValueError("Require k,digits >= 1 and an interior quota")
    quota = Q(quota)
    T = 1 / min(quota, 1 - quota)
    bits = k + (10**digits).bit_length() + T.numerator.bit_length() + 36
    for _ in range(3):
        try:
            return solve_at(k, T, digits, bits)
        except ArithmeticError:
            bits *= 2
    return solve_at(k, T, digits, bits)


def solve_at(k, T, digits, bits):
    rows = {}
    best = None
    for h in range(k - 1, -1, -1):
        ell = k - h
        # F >= P_{h+1} G_ell(T)/T >= 2^(h+1) G_ell(T)/T for h >= 1.
        # An all-low word has cost G_{k+1}(T).
        if h:
            floor = 2 ** (h + 1) * run(ell, T, bits)[0] / T
            if best is not None and floor > best:
                rows[h] = (floor, None)
                continue
            low, high, _ = mixed(h, ell, T, bits)
        else:
            low, high = run(k + 1, T, bits)[:2]
        rows[h] = low, high
        best = min(best, high) if best is not None else high
    worst = min(lower for lower, _ in rows.values())
    possible = sorted(h for h, (lower, _) in rows.items() if lower <= best)
    if not (0 < worst <= best and 1 / worst - 1 / best < Q(1, 10**digits)):
        raise ArithmeticError("Increase precision to tighten the bounds")
    return 1 / best, 1 / worst, possible, rows


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("depth", type=int)
    parser.add_argument("quota", type=Q, help="e.g. 1/20 or 0.05")
    parser.add_argument("--digits", type=int, default=12)
    args = parser.parse_args()
    lo, hi, possible, _ = solve(args.depth, args.quota, args.digits)
    print(
        "Candidate high,low counts in reverse order after reflection:",
        [(h, args.depth - h) for h in possible],
    )
    unit = 10**args.digits
    print(
        "Remaining error between",
        int(lo * unit),
        "and",
        -(-hi * unit // 1),
        "times 10^-" + str(args.digits),
    )
