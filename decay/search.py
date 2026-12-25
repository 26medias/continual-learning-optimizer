"""Reference implementation for exact rational convex oracles on [0, 1]."""

from fractions import Fraction as Q

RATE = Q(354, 1000)


def pivot(m):
    """Dyadic approximation to the balanced cut, with an a posteriori bound."""
    lo, hi = Q(0), Q(1)
    while True:
        x = (lo + hi) / 2
        if (1 - m) * x * x <= 4 * m * (1 - x) * RATE**2 and m * (1 - x) ** 2 <= 4 * (
            1 - m
        ) * x * RATE**2:
            return x
        if (1 - m) ** 2 * x**3 < m * m * (1 - x) ** 3:
            lo = x
        else:
            hi = x


def minimize(oracle, steps, a=Q(0), b=Q(1), bound=Q(1)):
    """Two endpoint values plus <= steps interior value/subgradient calls.

    Inputs must be rational. The function is convex and bound-Lipschitz
    on [a,b]. Returns a sampled point and lower and upper bounds on min f.
    """
    a, b, bound = Q(a), Q(b), Q(bound)
    assert a < b and bound > 0 and steps >= 0
    va, vb = Q(oracle(a)[0]), Q(oracle(b)[0])
    left = right = bound
    for remaining in range(steps, -1, -1):
        scale = (left + right) * (b - a)
        p = right / (left + right)
        m = p + (va - vb) / scale
        assert 0 <= m <= 1
        upper = min(va, vb)
        lower = va - left * m * (b - a)
        if not remaining or lower == upper:
            return (a if va <= vb else b), lower, upper
        z = a + pivot(m) * (b - a)
        f, g = map(Q, oracle(z))
        assert -left <= g <= right and f >= max(
            va - left * (z - a), vb - right * (b - z)
        )
        assert f - g * (z - a) <= va and f + g * (b - z) <= vb
        if g == 0:
            return z, f, f
        if g > 0:
            b, vb, right = z, f, g
        else:
            a, va, left = z, f, -g


def bounded_range(oracle, levels, steps):
    """For continuous convex functions of oscillation <= 1, no slope bound."""
    assert levels >= 2
    cuts = [Q(1, 2**i) for i in range(levels, 0, -1)]
    cuts += [1 - x for x in cuts[-2::-1]]
    first, last = 0, len(cuts) - 1
    while last - first > 1:
        j = (first + last) // 2
        f, g = oracle(cuts[j])
        if g == 0:
            return cuts[j], f, f
        if g > 0:
            last = j
        else:
            first = j
    a, b = cuts[first], cuts[last]
    point, lo, hi = minimize(oracle, steps, a, b, 1 / (b - a))
    return point, lo - cuts[0], hi
