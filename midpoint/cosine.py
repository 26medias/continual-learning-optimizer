"""Exact interval arithmetic shared by both midpoint stress tests."""

from fractions import Fraction as Q


def power_bounds(k):
    """Bound P_k for integer k >= 2 using Machin's identity and rational series."""
    if k < 2:
        raise ValueError("expected k >= 2")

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
