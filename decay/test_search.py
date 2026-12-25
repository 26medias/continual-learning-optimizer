"""Rational integration tests. Run with python3 -S test_search.py."""

from fractions import Fraction as Q
from random import Random

from check import fill, reply
from search import RATE, bounded_range, minimize, pivot


def test(rows, p, steps, tie, multiplier=Q(1)):
    calls = []

    def oracle(z):
        calls.append(z)
        mass, moment = reply(rows, z)
        ties = sum(w for w, y in rows if y == z)
        return (
            multiplier * (moment + z * (p - mass)),
            multiplier * (p - mass + tie * ties),
        )

    optimum = multiplier * fill(rows, p)
    if multiplier == 1:
        point, lo, hi = minimize(oracle, steps)
        assert len(calls) <= steps + 2 and hi - lo <= RATE**steps
    else:
        levels = steps + 4
        point, lo, hi = bounded_range(oracle, levels, steps)
        assert len(calls) <= steps + 2 + (2 * levels - 3).bit_length()
        assert all(0 < x < 1 for x in calls)
        assert hi - lo <= RATE**steps + Q(1, 2**levels)
    assert lo <= optimum <= hi == oracle(point)[0]


def main():
    rng = Random(2718)
    total = 0
    for i in range(300):
        raw = [rng.randint(1, 9) for _ in range(1 + i % 19)]
        rows = [(Q(w, sum(raw)), Q(rng.randrange(9), 8)) for w in raw]
        p = Q(rng.randint(1, 19), 20)
        for tie in (Q(0), Q(1, 2), Q(1)):
            test(rows, p, i % 17, tie)
            total += 1
    # Steep near the boundary. Each function has oscillation <= 1.
    for j in range(1, 41):
        delta = Q(1, 2**j)
        for p in [delta, 1 - delta]:
            rows = [(Q(1), p)]
            for tie in (Q(0), Q(1, 2), Q(1)):
                test(rows, p, j % 14, tie, 1 / delta)
                total += 1
    for j in range(1, 81):
        for m in (Q(1, 2**j), 1 - Q(1, 2**j)):
            x = pivot(m)
            assert (1 - m) * x * x <= 4 * m * (1 - x) * RATE**2
            assert m * (1 - x) ** 2 <= 4 * (1 - m) * x * RATE**2
    print(f"{total} minimizations and 160 pivot checks passed")


if __name__ == "__main__":
    main()
