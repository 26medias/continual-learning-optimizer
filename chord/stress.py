"""Exact stress tests for unequal quotas, ties and the reverse-word reduction."""

from fractions import Fraction as Q
from itertools import product
import math
from core import evaluate
from verify import forward, construct, moments


def ratios(n):
    first = [Q(i + 2, i) for i in range(1, n // 2 + 1)]
    return first + [Q(1)] * (n % 2) + [1 / r for r in first[::-1]]


def D(n):
    return math.prod([1 + r for r in ratios(n)], start=Q(1))


def hard(k, alpha):
    assert 0 < alpha <= Q(1, 2)
    ell = max(i for i in range(1, k + 1) if 2 * alpha * D(i - 1) <= 1)
    h = k - ell
    if h == 0:
        a = alpha
        b = 1 / D(k - 1) - alpha
    else:
        a = b = alpha / (2 * D(h) - 1)
    path = "H" * h + "L" * ell
    high = [a]
    low = [b]
    w = a + b
    for r in ratios(h):
        high.append(r * w)
        w *= 1 + r
    assert sum(high) == alpha
    for r in ratios(ell - 1):
        low.append(r * w)
        w *= 1 + r
    assert w <= 1
    x = high[:-1] + low
    caps = alpha, 1 - alpha
    ratio = evaluate(path, x, caps)[0]
    assert 1 + alpha * 2 ** (k - 1) <= ratio <= 1 + 320 * alpha * 2**k, (
        k,
        a,
        b,
        alpha,
        path,
        x,
        ratio,
    )
    # Exact forward check, positive separation for every split.
    items = construct(path, x, caps, eps=Q(1, 10**40))
    order, gap, initial = forward(items, alpha, k)
    assert order == path and gap == 1 and ratio <= initial <= ratio + Q(1, 10**17)


def check_instance(items, quota):
    w0, mean0 = moments(items)
    initial = (
        sum(
            x
            for x in sorted([v for v, m in items for _ in range(int(m))], reverse=True)[
                : int(quota)
            ]
        )
        - quota * mean0
    )
    assert initial > 0
    a, b = quota, w0 - quota
    caps = a, b
    alpha = min(caps) / w0
    history = []
    while a > 0 and b > 0 and len(items) > 1:
        _, mu = moments(items)
        high = [(v, w) for v, w in items if v >= mu]
        low = [(v, w) for v, w in items if v < mu]
        if not low:
            return
        h = sum(m for _, m in high)
        if h == a:
            return
        if h < a:
            a -= h
            items = low
            history.append(("H", h))
        else:
            low_mass = a + b - h
            b -= low_mass
            items = high
            history.append(("L", low_mass))
        _, mu = moments(items)
        gap = (
            sum(
                x
                for x in sorted([v for v, m in items for _ in range(int(m))], reverse=True)[
                    : int(a)
                ]
            )
            - a * mu
        )
        if gap == 0:
            return
        word = "".join(t for t, _ in history[::-1])
        values = []
        for char, amt in zip("HL", [a, b]):
            additions = [x for t, x in history[::-1] if t == char]
            values.extend(([amt] + additions)[:-1])
        model = evaluate(word, values, caps)[0]
        k = len(history)
        assert 1 + alpha * 2 ** (k - 1) <= model <= initial / gap
        assert model >= alpha * 2**k
        if quota * 2 == w0 and k == 3:
            # phi^5 = (11 + 5 sqrt(5))/2
            assert 2 * model > 11 and (2 * model - 11) ** 2 >= 125


def check():
    count = 0
    for scores in product(range(3), repeat=5):
        v = 0
        items = [(Q(0), Q(1))]
        for i, step in enumerate(scores):
            v += step
            items.append((Q(v), Q(1 + (i % 2))))
        if v == 0:
            continue
        for a in range(1, 8):
            check_instance(items, Q(a))
            count += 1
    print("weighted inputs and quotas:", count)
    count = 0
    for k in [1, 2, 3, 4, 5, 8, 12, 16, 32, 64]:
        for a in [Q(1, 2), Q(1, 3), Q(1, 100), Q(1, 10**6), Q(1, 2 ** (k + 2)), Q(1, 10**24)]:
            hard(k, a)
            count += 1
    print("constructed examples:", count)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require Python assertions")
    check()
