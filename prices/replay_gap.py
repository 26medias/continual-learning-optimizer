"""Test the interval lower bound using actual evolving polygon transcripts."""

from fractions import Fraction as F
from random import Random
from precision import bracket, core, residual_grid
from selection import query, opt
from check import to_items


def reply(lines, x):
    height, slope = max((a * x + h, -a) for a, h in lines)
    return height, -slope


def step(lines, old, xs, required):
    """Find a new vertex with enough headroom by searching in raw coordinates."""
    left = max(x for x, (v, g) in old.items() if g < 0)
    right = min(x for x, (v, g) in old.items() if g > 0)
    P, ng = old[left]
    Q, d = old[right]
    a = -ng
    z = (P + a * left - Q + d * right) / (a + d)
    L = P - a * (z - left)
    E = min(P, Q) - L
    assert E > 0
    # Seek a miss by direct evaluations of the two new segments. Include
    # exact boundary vertices and both signs. Never use the interval formula.
    for t in [F(0), F(1, 2), F(1, 4), F(3, 4)] + [F(j, 257) for j in range(1, 257)]:
        if t + required >= 1:
            continue
        H = L + t * E
        for y in (z - t * E / a, z + t * E / d):
            g = (H - P) / (y - left)
            f = (Q - H) / (right - y)
            if any(max(g * (x - y), f * (x - y)) <= required * E for x in xs):
                continue
            for k in (10, 20, 40, 80):
                eps = F(1, 2**k)
                gs = (g * (1 - eps), f * (1 - eps))
                proposal = lines + [(s, H - s * y) for s in gs]
                if all(reply(proposal, x)[0] > H + required * E for x in xs):
                    return proposal, E
    raise AssertionError("No admissible vertex found by the test grid")


def replay(rng, schedule, rule, rhos):
    a = F(rng.randrange(1, 100), rng.choice([2, 10, 20]))
    d = F(1, 2)
    h, k = rng.choice([(1, 1), (1, 3), (7, 1), (1, 30)])
    z = h / a
    right = z + k / d
    L = right + 5
    lines = [(-a - 1, F(0)), (F(1), F(0)), (-a, L + h), (d, L - d * z)]
    old = {x: reply(lines, x) for x in [F(0), right]}
    for b in schedule:
        lft = max(x for x, (v, g) in old.items() if g < 0)
        rgt = min(x for x, (v, g) in old.items() if g > 0)
        P, ng = old[lft]
        Q, d = old[rgt]
        a = -ng
        z = (P + a * lft - Q + d * rgt) / (a + d)
        gap = min(P, Q) - (P - a * (z - lft))
        if rule == 0:
            xs = residual_grid(z, a, d, gap, b)
        elif rule == 1:
            xs = [lft + (rgt - lft) * F(rng.randint(-5, 105), 100) for _ in range(b)]
        else:
            xs = [z] + [rng.choice(list(old)) for _ in range(b - 1)]
        lines, gap = step(lines, old, xs, rhos[b])
        assert all(reply(lines, x) == ans for x, ans in old.items())
        old.update((x, reply(lines, x)) for x in xs)
        model = [lines[0], lines[1]] + [(g, v - g * x) for x, (v, g) in old.items()]
        data = to_items(model)
        U = min(v for v, g in old.values())
        assert U - opt(data, 1) > rhos[b] * gap
        assert all(query(data, x) == (1 - g, v - g * x) for x, (v, g) in old.items())
        # Future steps use only supports actually seen, not hidden segments.
        lines = model


if __name__ == "__main__":
    rng = Random(112358)
    rhos = {b: bracket(core(b)[1])[0] * F(99, 100) for b in range(1, 7)}
    for rule in range(3):
        for j in range(50):
            replay(rng, [1, 2, 3, 4, 5, 6], rule, rhos)
    print("successive additive adversary steps", 900)
