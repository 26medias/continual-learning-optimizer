"""Exercise the analytic proof on explicit reverse histories, independently of chord/core.py.

Track actual score extrema and weighted sums in the limiting construction. Their
mean is exactly the previous extreme, including when the tie convention would
choose a different cut. Strict realizations are checked separately in replay.py.
These finite tests can detect algebra mistakes. The proof does not use them.
"""

from fractions import Fraction as Q
from pathlib import Path
from itertools import product
from typing import NamedTuple
from collections import Counter
import json

from cosine import power_bounds

ROOT = Path(__file__).resolve().parent
P = {k: power_bounds(k) for k in range(2, 18)}


class State(NamedTuple):
    a: Q
    b: Q
    f: Q
    y: Q
    z: Q


def states(word, pieces):
    """Undo cuts by placing one new atom with just the required first moment."""
    a, b = pieces["H"][0], pieces["L"][0]
    high_sum, low_sum = Q(1), Q(-1)
    hi, lo = 1 / a, -1 / b
    yield State(a, b, Q(1), -(a + b) * lo, (a + b) * (hi - lo))
    used = Counter()
    for c in word:
        used[c] += 1
        m = pieces[c][used[c]]
        assert m > 0
        w = a + b + m
        mean = hi if c == "H" else lo
        moment = w * mean - high_sum - low_sum
        if c == "H":
            a += m
            high_sum += moment
            hi = moment / m
        else:
            b += m
            low_sum += moment
            lo = moment / m
        assert lo < mean < hi and high_sum + low_sum == w * mean
        yield State(a, b, high_sum - a * mean, w * (mean - lo), w * (hi - lo))


def audit(word, values, counts):
    k = len(word)
    cut = word.count("H")
    pieces = {}
    # Pull a little mass away from the boundary so all added atoms are finite.
    for c, raw in [("H", values[:cut]), ("L", values[cut:])]:
        x = [Q(s) * Q(65535, 65536) for s in raw]
        pieces[c] = [*x, 1 - sum(x)]
    if word.endswith("H"):
        word = word.translate(str.maketrans("HL", "LH"))
        pieces["H"], pieces["L"] = pieces["L"], pieces["H"]
    trace = list(states(word, pieces))
    for n, state in enumerate(trace[1:], 1):
        counts["prefixes"] += 1
        assert state.z > P[n + 2][1]  # These specific examples are strict in (5).
        if len(set(word[:n])) == 2:
            counts["mixed"] += 1
            assert 2 * state.z > P[n + 3][1]
    end = trace[-1]
    assert end.a == end.b == 1
    if word == "H" * (k - 2) + "LL":
        assert end.f < P[k][0]
    else:
        assert end.f > P[k][1]
    if not word.endswith("HL") or word.count("L") < 2:
        return
    # Test the exact decomposition (7), including the mass constraints.
    prefix, run = word[:-1].rsplit("L", 1)
    n, j = len(prefix), len(run)
    a, b, f, y, z = trace[n]
    w, B = a + b, trace[n + 1].b
    q, r = a / w, (B - b) / w
    R = S = term = Q(1)
    for h in range(n + 1, n + j):
        a0 = trace[h].a
        t = (trace[h + 1].a - a0) / (a0 + B)
        term /= t
        S += term
        R *= 1 + t
    assert end.f == f + (1 + B) / w * S * z + (q + 1 / (r * w)) * y
    assert (1 + B) / w >= (1 + r) * R and 1 / w >= max(q, 1 - q + r)
    counts["equation 7"] += 1
    if j == 1 and a <= b:
        counts["alternating with low majority or tie"] += 1
        assert end.f > 1 + P[k][1]
    if j == 1 and a > b:
        counts["alternating with high majority"] += 1
        d = end.f - 1 - z - y
        assert d > 0 and d**2 >= 2 * z * y + y**2
        if n >= 2:
            assert y > 2 * P[n][1]
        if n == 2:
            counts["two-letter exception"] += 1
            assert y >= 10
        if n == 1:
            counts["one-letter exception"] += 1
            assert y >= 4 and (y >= Q(9, 2) or z > 13)


def main():
    data = json.loads((ROOT.parent / "chord" / "witnesses.json").read_text())
    counts = Counter()
    for k in range(4, 13):
        for suffix in product("HL", repeat=k - 1):
            word = "H" + "".join(suffix)
            audit(word, data[word], counts)
            counts["paths"] += 1
    assert counts["paths"] == 4088
    for key, n in counts.items():
        print(key, n)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    main()
