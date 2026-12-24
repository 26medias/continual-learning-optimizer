"""Build strict finite midpoint inputs from the root. Replay the original rule using fractions."""

from fractions import Fraction as Q
from pathlib import Path
import sys
from solve import bounds, bracket

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "chord"))
from verify import construct, forward
from core import evaluate, tangent


def example(k):
    n = k - 1
    bits = 3 * k + 96
    lp, hp, q = bracket(k, bits)
    c = Q(lp + hp, 2 * q)
    # Backward tail probabilities provide the t_i without using any of the
    # fitted vectors. Quantize only the final masses, rounding down.
    y = Q(0)
    t = []
    for _ in range(n - 1):
        y = c / (1 - y)
        t.append(y / (1 - y))
    rel = []
    w = Q(1)
    for r in t[::-1]:
        rel.append(w * r)
        w *= 1 + r
    b = 1 / (w - 1)
    grid = 2**bits
    vals = [Q(x * grid // 1, grid) for x in [*(b * r for r in rel), b, 1 - b]]
    word = "H" * (k - 2) + "LL"
    assert min(vals) > 0 and sum(vals[:-2]) <= 1 and sum(vals[-2:]) <= 1
    items = construct(word, vals, eps=Q(1, grid))
    observed, gap, initial = forward(items, Q(1), k)
    assert observed == word and gap == 1
    (a, d), (p, r) = bounds(k)
    assert Q(p, r) >= gap / initial >= Q(a, d) - Q(1, 2**k * 10**18)
    # Also sandwich the ratio of the proposed path using the earlier
    # posynomial certificate and the strict example.
    lower = tangent(word, vals)
    assert lower <= evaluate(word, vals)[0] <= initial
    assert lower <= Q(d, a) and initial >= Q(r, p)
    assert 0 < 2**k * (1 / lower - gap / initial) < Q(1, 10**16)
    return items


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Replay requires assertions.")
    for k in [*range(4, 17), 20, 24, 32, 48, 64]:
        items = example(k)
        print(k, len(items), "atoms, forward path and objective verified", flush=True)
