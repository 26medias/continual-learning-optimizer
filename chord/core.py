"""Worst-case ratio and forward derivatives for a word of reversed mean splits.

evaluate runs over either rational numbers or floats. Each side owns a group of
variables, its surviving mass and all additions except its last. A side that never
occurs starts at its budget. Last additions are eliminated by mass conservation.
"""

from itertools import product


def words(k):
    if k < 1:
        raise ValueError("positive depth required")
    for seq in product("HL", repeat=k - 1):
        yield "H" + "".join(seq)


def groups(word):
    n = word.count("H")
    return list(range(n)), list(range(n, len(word)))


class Dual:
    def __init__(self, value, gradient):
        self.v = value
        self.g = gradient

    def __add__(self, other):
        return Dual(self.v + other.v, [a + b for a, b in zip(self.g, other.g)])

    def __mul__(self, other):
        return Dual(self.v * other.v, [a * other.v + b * self.v for a, b in zip(self.g, other.g)])

    def __truediv__(self, other):
        v = self.v / other.v
        return Dual(v, [(a - v * b) / other.v for a, b in zip(self.g, other.g)])


def evaluate(word, values, caps=(1, 1)):
    n = len(word)
    assert n == len(values) and n and set(word) <= set("HL")
    xs = [Dual(v, [int(i == j) for j in range(n)]) for i, v in enumerate(values)]
    remaining = [list(reversed(g)) for g in groups(word)]
    one = Dual(values[0] ** 0, [0] * n)
    full = [Dual(one.v * cap, [0] * n) for cap in caps]
    masses = [xs[g.pop()] if g else u for g, u in zip(remaining, full)]
    dist = [one / a for a in masses]
    ratio = one
    for ch in word:
        s = int(ch == "L")
        ratio = ratio + masses[1 - s] * dist[s]
        dist[1 - s] = dist[1 - s] + dist[s]
        if remaining[s]:
            m = xs[remaining[s].pop()]
            dist[s] = (masses[0] + masses[1]) * dist[s] / m
            masses[s] = masses[s] + m
        else:
            masses[s] = full[s]
            # dist[s] is never used again for an increment.
    return ratio.v, ratio.g


def tangent(word, values, caps=(1, 1)):
    """A lower bound using log convexity and log(t) <= t-1 at nonpositive slopes."""
    f, g = evaluate(word, values, caps)
    assert max(g) <= 0
    return (
        f
        - sum(x * d for x, d in zip(values, g))
        + sum(cap * min([0] + [g[i] for i in group]) for cap, group in zip(caps, groups(word)))
    )
