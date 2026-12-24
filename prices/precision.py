"""Rational tests for contraction of the transcript's additive uncertainty.

This module independently solves the interval covering problem at a given
starting state by a finite greedy sweep. It does not use the c_j recurrence in
that sweep. Maxima of the curved edge are enclosed by rational square roots.
"""

from fractions import Fraction as F
from math import isqrt


def boundary(p, rho, cap, theta=F(1), bits=100):
    """Max of g(s)=s-rho/(1-theta*(s/p-rho)) for p*rho<=s<=cap.

    theta is m/k on the current arm. Return a downward/upward enclosure of
    the maximum (with a possible cap at the current price). The only
    interior stationary point has denominator sqrt(theta*rho/p).
    """
    assert 0 < p < 1 and 0 < rho < 1 and p * rho <= cap <= p and 0 <= theta <= 1
    if theta == 0:
        return cap - rho, cap - rho
    D = 1 - theta * (cap / p - rho)
    u = theta * rho / p
    if u >= 1:
        v = p * rho - rho
        return v, v
    if u <= D * D:
        v = cap - rho / D
        return v, v
    scale = 1 << bits
    low = F(isqrt((u.numerator * scale * scale) // u.denominator), scale)
    val = p * (rho + (1 - 2 * low) / theta)
    return val - 2 * p / (theta * scale), val


def arm(p, rho, theta, n, up):
    """Outer-to-inner simulation. Record the needed common price threshold."""
    cap = p
    out = []
    for _ in range(n):
        if cap <= p * rho and out:
            out.extend([-(1 - p) * rho] * (n - len(out)))
            break
        edge = boundary(p, rho, cap, theta)[int(up)]
        # Directed rounding keeps the rational sizes bounded as the nested
        # rational functions would otherwise double in length at each step.
        scale = 1 << 96
        edge = F(-((-scale * edge) // 1) if up else (scale * edge) // 1, scale)
        out.append(edge)
        cap = edge
    return out


def possible(p, rho, n, tl=F(1), tr=F(1), up=False):
    """Direct intersection of the allowable central price ranges."""
    left_side = arm(p, rho, tl, n, up)
    r = arm(1 - p, rho, tr, n, up)
    return any(
        max(x, -(1 - p) * rho) <= min(-y, p * rho)
        for x, y in zip(left_side, reversed(r))
    )


def core(n):
    """Return p and S defining the easiest state and sharp lower envelope."""
    c = [F(0), F(2)]
    while len(c) < (n + 1) // 2 + 2:
        c.append(c[-1] + 1 / c[-1])
    k = (n + 1) // 2
    S = c[k] ** 2 + c[n + 1 - k] ** 2
    return c[k] ** 2 / S, S


def bracket(S):
    lo, hi = F(0), F(1)
    for _ in range(65):
        x = (lo + hi) / 2
        if (1 + x) ** 2 > S * x:
            lo = x
        else:
            hi = x
    return lo, hi


def check():
    count = 0
    for n in range(1, 17):
        p, S = core(n)
        lo, hi = bracket(S)
        # Avoid endpoint dependence on whether a root is exactly dyadic.
        lo -= F(1, 2**60)
        hi += F(1, 2**60)
        assert not possible(p, lo, n)
        assert possible(p, hi, n, up=True)
        for i in range(1, 41):
            for tl, tr in [(F(1), F(1)), (F(0), F(1)), (F(1), F(1, 7))]:
                s = F(i, 41)
                assert not possible(s, lo, n, tl, tr)
                assert possible(s, F(1, n + 1) + F(1, 10**9), n, tl, tr, True)
                count += 1
        # The hard end of the envelope approaches 1/(n+1).
        assert not possible(
            F(1, 10**8), F(1, n + 1) - F(1, 10**6), n, F(1), F(1, 10**8)
        )
        print(
            n,
            f"{float(p):.10f}",
            f"{float(lo):.10f}",
            f"{1 / (n + 1):.10f}",
            flush=True,
        )
    print("finite-state checks", count)


def residual_grid(z, a, d, gap, count):
    """Equal spacing over the intersection of the current sublevel set
    of the tangent model with the bracket. Its length is gap*(1/a+1/d).
    """
    return [
        z - gap / a + gap * (1 / a + 1 / d) * j / (count + 1)
        for j in range(1, count + 1)
    ]


if __name__ == "__main__":
    check()
