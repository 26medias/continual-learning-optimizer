"""Exact replay of the finite adversary and direct tests on weighted lists."""

from fractions import Fraction as Q
from pathlib import Path
from random import Random
from typing import NamedTuple

BETA = Q("0.29385")
HALF = Q(1, 2)
CENTER = 19
if not __debug__:
    raise SystemExit("Run with assertions enabled.")


class State(NamedTuple):
    m: Q
    p: Q
    f: Q
    cut: Q
    mass: Q
    target: int


class Edge(NamedTuple):
    target: int
    mass: Q
    start: Q
    width: Q
    low: Q
    high: Q


def read_graph(path=Path(__file__).with_name("graph.txt")):
    rows = path.read_text().splitlines()
    assert rows[0].split() == "mean quota potential cut mass left".split()
    return [State(*map(Q, row.split()[:-1]), int(row.split()[-1])) for row in rows[1:]]


def diameter(m, p):
    return min(m, p) - m * p


def reply(rows, price):
    mass = moment = Q(0)
    for w, v in rows:
        if v >= price:
            mass += w
            moment += w * v
    return mass, moment


def fill(rows, quota):
    value = Q(0)
    for w, v in sorted(rows, key=lambda item: -item[1]):
        take = min(w, quota)
        value += v * take
        quota -= take
    assert quota == 0
    return value


def construct(states):
    n = len(states)
    assert n == 2 * CENTER + 1 and states[CENTER][:3] == (HALF, HALF, 1)
    edges = []
    for i, (m, p, f, x, r, j) in enumerate(states):
        mu, pi, g, y, _, _ = states[n - 1 - i]
        assert mu + m == pi + p == x + y == 1 and f == g
        assert 0 < m < 1 and 0 < p < 1 and 0 < x < 1 and f > 0
        assert diameter(m, p) >= Q(3, 80) * f and 0 <= j < n
        u, v, h, *_ = states[j]
        w = BETA * f / (r * h)
        s = p - r * v
        lower = w * (s + r * u)
        upper = x + s * (1 - x) - w * (1 - s - r * u)
        assert lower < m < upper and 0 < w < x
        theta = (m - lower) / (upper - lower)
        a = theta * (x - w)
        h = (1 - theta) * w + theta
        t = 1 - r - s
        delta = min(a / s, (1 - h) / t) / 2
        edges.append(Edge(j, r, a, w, a - s * delta, h + t * delta))
    graph = []
    for i, left in enumerate(edges):
        j, r, a, w, lo, hi = edges[n - 1 - i]
        right = Edge(n - 1 - j, r, 1 - a - w, w, 1 - hi, 1 - lo)
        graph.append((left, right))
    return graph


def verify(states, graph):
    # Check actual placements, independently of the formula for theta.
    for i, (left, right) in enumerate(graph):
        m, p, f, x, *_ = states[i]
        assert left.start + left.width < x < right.start
        for j, r, a, w, lo, hi in (left, right):
            u, v, g, *_ = states[j]
            below, above = 1 - p - r * (1 - v), p - r * v
            assert 0 < lo < a < a + w < hi < 1
            assert min(below, r, above) > 0 and below + r + above == 1
            assert lo * below + r * (a + w * u) + hi * above == m
            assert r * w * g >= BETA * f


def lift(rows, edge, states, i):
    j, r, a, w, lo, hi = edge
    s = states[i].p - r * states[j].p
    return [(1 - r - s, lo), (s, hi)] + [(r * t, a + w * y) for t, y in rows]


def replay(states, graph, rng, start, length):
    # Work in global coordinates. Include cuts, endpoints and padding ties.
    i, a, w = start, Q(0), Q(1)
    path = []
    for _ in range(length):
        left, right = graph[i]
        cut = states[i].cut
        z = rng.choice(
            [
                cut,
                left.low,
                left.high,
                right.low,
                right.high,
                Q(0),
                Q(1),
                Q(rng.randrange(-10, 111), 100),
            ]
        )
        edge = left if z >= cut else right
        path.append((i, edge, a + w * z))
        i, a, w = edge.target, a + w * edge.start, w * edge.width
    m, p = states[i][:2]
    one = [(Q(1), m)]
    two = [(1 - m, m / 2), (m, (1 + m) / 2)]
    for parent, edge, _ in reversed(path):
        one, two = (lift(rows, edge, states, parent) for rows in (one, two))
    m, p, f = states[start][:3]
    for rows in (one, two):
        assert all(weight > 0 and 0 < value < 1 for weight, value in rows)
        assert reply(rows, 0) == (1, m)
    for _, _, x in path:
        assert reply(one, x) == reply(two, x)
    assert fill(two, p) - fill(one, p) >= Q(3, 160) * f * BETA**length


if __name__ == "__main__":
    states = read_graph()
    graph = construct(states)
    verify(states, graph)
    print(f"{len(states)} states, {2 * len(graph)} edges verified at {BETA}")
    rng = Random(20261224)
    count = queries = 0
    for i in range(len(states)):
        for depth in (1, 2, 3, 5, 9, 16):
            replay(states, graph, rng, i, depth)
            count += 1
            queries += depth
    print(f"{count} indistinguishable pairs, {queries} matching replies")
