"""Reconstruct adversarial finite score lists from the scalar roots. Replay exact mean cuts."""

from fractions import Fraction as Q
from pathlib import Path
import sys

from solve import mixed, parameter, solve

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "chord"))
from verify import construct, forward  # noqa: E402


def pieces(n, start, end, bits):
    """Take the low endpoint of the parameter interval and round masses down."""
    if n == 1:
        return []
    p, _, q = parameter(n, end / start, bits)
    c = Q(p, q)
    y = Q(0)
    ratios = []
    for _ in range(n - 1):
        y = c / (1 - y)
        ratios.append(y / (1 - y))
    masses = []
    w = start
    for t in reversed(ratios):
        masses.append(Q(w * t * q // 1, q))
        w *= 1 + t
    assert min(masses) > 0 and start + sum(masses) <= end
    return masses


def example(T, k, h, bits=144):
    T = Q(T)
    ell = k - h
    if h:
        b = mixed(h, ell, T, bits)[2]
        x = pieces(h + 1, b, 1 + b, bits) + [b] + pieces(ell, 1 + b, T, bits)
    else:
        x = pieces(k + 1, Q(1), T, bits)
    word = "H" * h + "L" * ell
    items = construct(word, x, (Q(1), T - 1), eps=Q(1, 2**bits))
    seen, gap, initial = forward(items, Q(1), k)
    assert seen == word and gap == 1
    return gap / initial


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    count = 0
    cases = [
        (Q(2), 5),
        (Q(3), 2),
        (Q(19, 7), 6),
        (Q(11, 3), 8),
        (Q(10), 9),
        (Q(100), 11),
        (Q(1000), 12),
    ]
    for T, k in cases:
        _, _, _, rows = solve(k, 1 / T, 16)
        for h, (low, high) in rows.items():
            r = example(T, k, h)
            assert r <= 1 / low
            if high is not None:
                assert r >= 1 / high - Q(1, 10**20)
            count += 1
    print(count, "canonical paths verified with exact scores")
    for T, k in [(Q(100), 24), (Q(13, 5), 24), (Q(1000), 16), (Q(5), 32)]:
        lo, hi, options, _ = solve(k, 1 / T, 18)
        (h,) = options
        r = example(T, k, h)
        assert lo - Q(1, 10**20) <= r <= hi
        print("replay", T, k, h, k - h, float(r))
