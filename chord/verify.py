"""Verify finite-depth certificates using only the Python standard library.

All inequalities and the forward mean-split runs use exact fractions.
No floating point operations enter the checks or reported interval endpoints.
"""

import csv
import json
from fractions import Fraction as Q
from pathlib import Path
from core import words, groups, tangent, evaluate

ROOT = Path(__file__).resolve().parent


def moments(items):
    w = sum(m for _, m in items)
    return w, sum(x * m for x, m in items) / w


def construct(word, values, caps=(Q(1), Q(1)), eps=Q(1, 10**24)):
    # Reverse the given sequence with strictly separated tails, in score space.
    added = []
    for g, cap in zip(groups(word), caps):
        pieces = [(1 - eps) * values[i] for i in g]
        pieces.append(cap - sum(pieces))
        assert min(pieces) > 0
        added.append(pieces[::-1])
    a, b = (row.pop() for row in added)
    items = [(1 / a, a), (-1 / b, b)]
    for s in word:
        w, mu = moments(items)
        edge = (max if s == "H" else min)(x for x, _ in items)
        target = edge + eps * (edge - mu)
        m = added[int(s == "L")].pop()
        items.append((target + (target - mu) * w / m, m))
    return items


def forward(items, quota, k):
    # Exact fractional selection by sorting, then k actual splits without using
    # any information about the construction or the derivative recurrence.
    _, mu = moments(items)
    best, left = 0, quota
    for x, m in sorted(items, reverse=True):
        best += x * min(left, m)
        left -= min(left, m)
    assert left == 0
    baseline = best - quota * mu
    assert baseline > 0
    fixed = 0
    path = ""
    for _ in range(k):
        w, mean = moments(items)
        assert 0 < quota < w
        high = [(x, m) for x, m in items if x >= mean]
        h = sum(m for x, m in high)
        if h >= quota:
            path += "L"
            items = high
        else:
            path += "H"
            items = [(x, m) for x, m in items if x < mean]
            fixed += sum(x * m for x, m in high)
            quota -= h
    gap = best - fixed - quota * moments(items)[1]
    return path[::-1], gap, baseline


def quick_three():
    for w, x, expected in [
        ("HHH", [Q(1, 3)] * 3, Q(61)),
        ("HLL", [Q(1), Q(2, 5), Q(3, 5)], Q(77, 6)),
        ("HLH", [Q(3, 5), Q(2, 5), Q(1, 2)], Q(289, 24)),
    ]:
        assert tangent(w, x) == expected > 12
    for b in [Q(1, 5), Q(309, 1000), Q(1)]:
        v = evaluate("HHL", [Q(1, 2), Q(1, 2), b])[0]
        assert v == (1 + b) * (1 + 2 * b) ** 2 / b


def print_decimal(n, digits):
    return f"{n // 10**digits}.{n % 10**digits:0{digits}}"


def verify(data, depth=12, digits=14):
    quick_three()
    assert len(data) == 2**depth - 1
    for k in range(1, depth + 1):
        certs = []
        for word in words(k):
            x = [Q(s) for s in data[word]]
            assert (
                len(x) == k and min(x) > 0 and all(sum(x[i] for i in g) <= 1 for g in groups(word))
            )
            lb = tangent(word, x)
            assert lb > 1
            certs.append((lb, word, x))
        certs.sort()
        lb, word, x = certs[0]
        # An explicit adversarial input suffices for the opposite inequality.
        items = construct(word, x)
        path, gap, initial = forward(items, Q(1), k)
        assert path == word and gap == 1
        assert lb <= evaluate(word, x)[0] <= initial
        if len(certs) > 1:
            assert certs[1][0] > initial
        lo = 1 - 1 / lb
        hi = 1 - 1 / initial
        assert 0 < hi - lo < Q(1, 10**13)
        scale = 10**digits
        below = (lo * scale) // 1
        above = -((-hi * scale) // 1)
        assert above - below <= 10
        result = [k, len(certs), word, print_decimal(below, digits), print_decimal(above, digits)]
        print(*result, flush=True)
        yield result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Verification requires Python assertions")
    records = list(verify(json.loads((ROOT / "witnesses.json").read_text())))
    with (ROOT / "bounds.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["depth", "patterns", "worst_reverse_pattern", "gain_lower", "gain_upper"])
        writer.writerows(records)
