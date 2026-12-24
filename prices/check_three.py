"""Independent rational replays for the three-price result.

For each side of a proposed second price, produce two pairs of actual lists.
At every possible last price, at least one pair gives identical complete
replies but has an optimum ratio strictly below the proposed upper bound.
"""

from fractions import Fraction as F
from random import Random
from math import isqrt
from three import TABLE, estimate, compact_reply, window
from selection import opt, query
from check import to_items

EPS = F(1, 10**30)


def critical_height(Q, X, r, L, U):
    grid = 10**36
    h = Q - F(isqrt(int(grid**2 * (1 - r) * Q * (Q + X))), grid)
    return max(L, min(h, r * U - EPS))


def candidates(B, t, r, negative, H):
    if negative:
        L = t / (1 - H + t)
        a = (1 - H) / t
        h = critical_height(H, -t, r, L, H)
        yield h, h  # vertex on right ray, pushes interval to the right
        h = L if (1 - r) * a >= r else r * H - EPS
        yield t + (H - h) / a, h
    else:
        L = (1 + B * (H - t)) / (1 + B)
        U = min(F(1), H)
        h = critical_height(1, t - H, r, L, U)
        yield t - H + h, h
        h = critical_height(H, B * t - 1, r, L, U)
        yield (1 - h) / B, h


def lists(B, t, r, negative, H, y, h):
    """Replace an ideal V by one with the true exterior rays and tie rule."""
    # Tiny slack makes the prescribed left derivatives active just before 0
    # and t. In particular a contact at t=H can still have slope below one.
    h += EPS / 10
    tiny = EPS**2
    lines = [(-B, F(0)), (F(1), F(0)), (-B + tiny, F(1))]
    if negative:
        lines.append(((H - 1) / t, F(1)))
        m = (h - H) / (y - t)
        n = 1 - tiny
    else:
        lines.append((1 - tiny, H - t * (1 - tiny)))
        m = (h - 1) / y
        n = (H - h) / (t - y) - tiny
    assert m < 0 < n
    lines.extend([(m, h - m * y), (n, h - n * y)])
    cap = h / r + tiny
    assert h / r < cap < min(F(1), H)
    low = to_items(lines)
    high = to_items(lines + [(0, cap)])
    assert opt(low, 1) == h and opt(high, 1) == cap
    assert opt(low, 1) < r * opt(high, 1)
    for rows in (low, high):
        assert sum(w for w, _ in rows) == 1 + B
        assert sum(w * v for w, v in rows) == 0
        for x, value in [(0, 1), (t, H)]:
            a, b = query(rows, x)
            assert b + (1 - a) * x == value
            assert (a > 1) == (x == 0 or negative)
    # Only within this closed interval can the lift to cap change any
    # aggregate. Outside it an unchanged support strictly exceeds the floor.
    return low, high, (y + (cap - h) / m, y + (cap - h) / n)


def witnesses(B, t, r, negative, H):
    left, right = [
        lists(F(B), t, r, negative, H, y, h)
        for y, h in candidates(B, t, r, negative, H)
    ]
    sep = (left[2][0] + right[2][1]) / 2
    assert right[2][1] < sep < left[2][0]
    for x in (0, t):
        assert (
            len({query(rows, x) for triple in [left, right] for rows in triple[:2]})
            == 1
        )
    for x in [0, t, -10, 10, sep, *left[2], *right[2]]:
        low, high, _ = left if x <= sep else right
        assert query(low, x) == query(high, x)


def trials():
    rng = Random(567891)
    count = 0
    for B, (t, r, upper, neg, pos) in TABLE.items():
        witnesses(B, t, upper, True, neg)
        witnesses(B, t, upper, False, pos)
        for j in range(240):
            # Include ties at the mean and large score scales.
            if j % 5 == 0:
                rows = [(1, -1), (B - 1, 0), (1, 1)] if B > 1 else [(1, -1), (1, 1)]
            elif j % 5 == 1:
                rows = [(B, 0), (1, 0)]
            else:
                rows = [
                    (
                        rng.randrange(1, 10000),
                        rng.randrange(-10, 11) * 10 ** rng.randrange(5),
                    )
                    for _ in range(rng.randrange(2, 25))
                ]
            W = sum(w for w, v in rows)
            T = sum(w * v for w, v in rows)
            for A in (F(W, B + 1), F(W * B, B + 1)):
                log = []

                def worker(x, need_bit):
                    log.append(need_bit)
                    value, bit = compact_reply(rows, A, F(T, W), x)
                    return value, bit if need_bit else None

                ans = estimate(W, T, A, worker)
                exact = opt(rows, A)
                assert r * exact <= ans <= exact
                assert log in ([True], [True, True], [True, True, False])
                count += 1
    print(
        "Verified",
        count,
        "compressed estimates and 24 pairs with disjoint revealing intervals.",
    )
    for t, h, neg in [(F(2, 5), F(3, 4), True), (F(3, 5), F(7, 8), False)]:
        assert window(1, t, F(47, 50), neg, h, h).obstruction > 0
        witnesses(1, t, F(47, 50), neg, h)
    print("Verified the two outer obstructions for hiding the middle bit.")


if __name__ == "__main__":
    trials()
