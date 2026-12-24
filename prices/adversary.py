"""Replay adaptive lower bounds against arbitrary rational queries.

Construct the final lists only AFTER replying. Check every earlier mass and sum
from scratch on both lists, including repeated contacts and queries out of order.
"""

from fractions import Fraction as F
from random import Random
from selection import query, opt, below_root
from check import to_items


class Adversary:
    def __init__(self, q):
        self.q = F(q)
        self.lines = [(-self.q - 1, F(0)), (-self.q, F(1)), (F(1), F(0))]
        self.u, self.P, self.Q = F(0), F(1), F(1)
        self.history = [(F(0), (1 + self.q, F(1)))]
        self.right = False

    @property
    def L(self):
        return (self.P + self.q * self.u) / (1 + self.q)

    @property
    def w(self):
        return self.L / min(self.P, self.Q)

    def batch(self, xs, remaining, sharp):
        b = len(xs)
        w = self.w
        power = 4**remaining if sharp and not self.right else 1
        scale = min(self.P, self.Q)
        rho = below_root(power * w, b + 1) if power * w < 1 else F(1)
        if rho >= F(1, 4):
            return False
        levels = [scale * w / rho**i for i in range(1, b + 1)]
        places = sorted(xs)
        i = next((j for j in range(b) if places[j] > levels[j]), b)
        delta = F(1, 2)
        if i < b:
            self.Q = levels[i]
        if sharp and (i < b or self.right):
            # For a current type B use the incoming cutoff.
            z = (scale if self.right else self.Q) / self.P
            delta = 2 * below_root(z, 2)
            if delta >= 1:
                return False
        if i and places[i - 1] > self.u:
            x = places[i - 1]
            c = min(self.q, (1 - delta) * self.P / (x - self.u))
            self.lines.append((-c, self.P + c * self.u))
            self.P -= c * (x - self.u)
            self.u, self.q = x, c
        self.right |= i < b
        assert self.u <= self.L < min(self.P, self.Q)
        if not sharp:
            assert self.w ** (b + 1) <= 4 ** (b + 1) * w
        # Simulate a support oracle directly, without the item representation.
        for x in xs:
            value, g = max((a * x + h, -a) for a, h in self.lines)
            self.history.append((x, (1 + g, value + g * x)))
        return True

    def check(self):
        low = to_items(self.lines)
        U = min(self.P, self.Q)
        high = to_items(self.lines + [(0, U * (1 - F(1, 10**12)))])
        assert opt(low, 1) == self.L
        assert abs(opt(high, 1) - U) <= U * F(1, 10**12)
        for x, reply in self.history:
            assert query(low, x) == query(high, x) == reply
        return len(self.history)


def scale_family():
    R, n = 8, 20
    a = F(1, 4 * R ** (2 * n))
    xs = [a * R**j for j in range(n)]
    heights = [F(1, 2 * R**j) for j in range(n)]
    lines = [(1 - 1 / a, F(0))]
    u, p = F(0), F(1)
    lists = []
    for x, h in zip(xs, heights):
        g = (h - p) / (x - u)
        lines.append((g, p - g * u))
        lists.append(to_items(lines + [(F(1), F(0))]))
        u, p = x, h
    for j, items in enumerate(lists):
        assert xs[j] < opt(items, 1) <= 2 * xs[j]
        for x in [F(0)] + [y * k / 2 for k in range(1, 9) for y in xs]:
            if x <= xs[j]:
                assert query(items, x) == query(lists[-1], x)
            if x > 2 * xs[j]:
                assert query(items, x) == (0, 0)
    print("common-chain randomized instances", n)


def nest(bits):
    left, w, h, s = F(0), F(1), F(1), F(1, 2)
    lines = [(F(-1), F(0)), (-s, h), (F(1), F(0))]
    intervals = []
    for bit in bits:
        a, b = (F(1, 6), F(1, 3)) if not bit else (F(2, 3), F(5, 6))
        drop = (F(1, 8) if not bit else F(3, 20)) * s * w
        g, f = -drop / (a * w), drop / ((1 - b) * w)
        lines.extend([(g, h - g * left), (f, h - f * (left + w))])
        left, w, h, s = left + a * w, (b - a) * w, h - drop, s / 8
        intervals.append((left, left + w))
    items = to_items(lines + [(F(0), h)])
    assert opt(items, 1) == h
    return items, h, intervals


def precision_family():
    from itertools import product

    n = 8
    cases = {bits: nest(bits) for bits in product(range(2), repeat=n)}
    hs = sorted(h for _, h, _ in cases.values())
    assert all(y - x > F(1, 2 * 48**n) for x, y in zip(hs, hs[1:]))
    seen = {}
    for bits, (items, h, intervals) in cases.items():
        for i, (left, r) in enumerate(intervals, 1):
            for x in (left - F(1, 6 ** (n + 1)), r + F(1, 6 ** (n + 1))):
                ans = query(items, x)
                assert ans == seen.setdefault((bits[:i], x), ans)
    print("separated precision instances", len(cases))


if __name__ == "__main__":
    rng = Random(23902)
    count = total = 0
    for sharp in (False, True):
        for schedule in [[1] * 4, [2, 1, 3], [4, 2], [1, 2, 1], [8]]:
            for repeat in range(70):
                adv = Adversary(2 ** rng.randint(60, 220))
                for j, b in enumerate(schedule):
                    U = min(adv.P, adv.Q)
                    xs = [
                        rng.choice(
                            [
                                adv.u,
                                adv.Q,
                                -U,
                                adv.L,
                                U * 2,
                                U * F(rng.randint(1, 8), 2 ** rng.randint(3, 180)),
                                adv.history[-1][0],
                            ]
                        )
                        for _ in range(b)
                    ]
                    if repeat % 2:
                        xs = [
                            U
                            * below_root(adv.w, b + 1) ** (i + 1)
                            * F(rng.randint(1, 9), 5)
                            for i in range(b)
                        ]
                    if not adv.batch(xs, len(schedule) - j, sharp):
                        break
                total += adv.check()
                count += 1
    print("transcript pairs", count, "past queries checked", total)
    scale_family()
    precision_family()
