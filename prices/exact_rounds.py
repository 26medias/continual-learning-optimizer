"""Exact arithmetic replays for the finite-list supplement. Standard Python only."""

from fractions import Fraction as F
from itertools import accumulate, product
from random import Random

from selection import opt, query, run, selected


def check_recovery(items, quota, d):
    """Only a bound d on the distinct score count is used to set the budget."""
    W = sum(w for w, _ in items)
    T = sum(w * v for w, v in items)
    if d == 1:
        assert opt(items, quota) == 0
        return
    ans = run(W, T, quota, lambda x: query(items, x), [1] * (d - 2), method="kelley")
    assert ans.lower == opt(items, quota)
    assert len(ans.queries) <= d - 1
    fractions = [sum(c for c, rule in ans.mix if selected(rule, v)) for _, v in items]
    assert all(0 <= f <= 1 for f in fractions)
    assert sum(f * w for f, (w, _) in zip(fractions, items)) == quota
    assert sum(f * w * v for f, (w, v) in zip(fractions, items)) == (
        ans.lower + quota * F(T, W)
    )


def replay(weights, quota, width, seed):
    """One common adversary against a finite set of adaptive policies.

    We even supply the active mean in the simulated batches. The scale of the
    split in a round is common to all policies. Their earlier transcripts
    must survive every subsequent split.
    """
    n = len(weights)
    rng = Random(seed)
    scores = [F(0)] * n
    logs = [[] for _ in range(3)]
    lo, hi = 0, n - 1
    a, M, c, radius = quota, sum(weights), F(0), F(1)

    def items():
        return list(zip(weights, scores))

    def verify():
        rows = items()
        assert sum(w * v for w, v in rows) == 0
        for log in logs:
            for x, q in log:
                assert query(rows, x) == q
        assert all(-1 < v < 1 for v in scores)

    def interactive(log):
        if not log:
            return (F(0),)
        # Mean of each reported tail above a price in the previous batch.
        return tuple(s / m for _, (m, s) in log[-width:] if m)

    for j in range(n - 2):
        assert 0 < a < M
        batches = [
            (c,),
            tuple(c + F(i, 2 ** (10 * j + 6)) for i in range(-width, width + 1)),
            interactive(logs[2])
            + tuple(F(rng.randrange(-32, 33), 32) for _ in range(width)),
        ]
        distances = [abs(x - c) for xs in batches for x in xs if x != c]
        delta = min([radius, *distances]) / 2
        top = weights[hi] < a
        i = hi if top else lo
        w = weights[i]
        direction = 1 if top else -1
        scores[i] = c + direction * (M - w) * delta / M
        c -= direction * w * delta / M
        if top:
            hi -= 1
            a -= w
        else:
            lo += 1
        M -= w
        assert 0 < a < M
        scores[lo : hi + 1] = [c] * (hi - lo + 1)
        radius = min(abs(scores[i] - c), w * delta / (M + w)) / 2
        for xs, log in zip(batches, logs):
            log.extend((x, query(items(), x)) for x in xs)
        verify()

    assert hi == lo + 1
    gains = []
    for j in range(1, 6):
        delta = radius * j / 6
        scores[lo] = c - weights[hi] * delta / M
        scores[hi] = c + weights[lo] * delta / M
        verify()
        assert all(x < y for x, y in zip(scores, scores[1:]))
        gains.append(opt(items(), quota))
        check_recovery(items(), quota, n)
    diffs = [y - x for x, y in zip(gains, gains[1:])]
    assert min(diffs) == max(diffs) > 0
    return sum(map(len, logs))


def main():
    # Four rows from the reading guide. The second price is 19/19.
    for x, y, value in [(F(19, 10), F(19, 10), F(19, 10)), (1, 10, 10)]:
        rows = [(80, F(-19, 80)), (10, 0), (9, x), (1, y)]
        assert sum(w * v for w, v in rows) == 0
        assert query(rows, 0) == (20, 19) and query(rows, 1) == (10, 19)
        assert opt(rows, 1) == value
    tested = 0
    for n in range(2, 6):
        weights = [1, 3, 2, 4, 5][:n]
        for scores in product((-1, 0, 2), repeat=n):
            rows = list(zip(weights, scores))
            for k in range(1, sum(weights) * 2):
                check_recovery(rows, F(k, 2), len(set(scores)))
                tested += 1
    print(f"Verified {tested} fills including ties and fractional boundaries.")
    rng = Random(420)
    families = replies = 0
    for n in range(2, 11):
        for weights in ([F(1)] * n, [F(rng.randrange(1, 100), 17) for _ in range(n)]):
            W = sum(weights)
            for a in [
                W / 100,
                W / 2,
                W * 99 / 100,
                *list(accumulate(reversed(weights)))[:-1],
            ]:
                replies += replay(weights, a, 7, families)
                families += 1
    print(
        f"Verified {families} families of five optima sharing {replies} final price replies."
    )


if __name__ == "__main__":
    main()
