"""Independent calculation of the objective and selected gradients in score coordinates.

Reconstruct the absolute edge scores and selected sum at limiting separation zero.
Polynomial interpolation avoids relying on the derivative implementation in core.py.
Calculations at infeasible points use the algebraic extension of the same expression.
"""

from fractions import Fraction as Q
import json
from core import evaluate
from verify import ROOT


def initial(word, x, caps):
    split = word.count("H")
    left = iter(x[:split])
    right = iter(x[split:])
    A, B = map(Q, caps)
    a, b = next(left, A), next(right, B)
    hi, lo = 1 / a, -1 / b
    mu = Q(0)
    top_sum = Q(1)
    for i, ch in enumerate(word):
        if ch == "H":
            shift_mass = (a + b) * (hi - mu)
            mu = hi
            if "H" in word[i + 1 :]:
                m = next(left)
                hi += shift_mass / m
            else:
                m = A - a
            top_sum += m * mu + shift_mass
            a += m
        else:
            shift_mass = (a + b) * (lo - mu)
            mu = lo
            if "L" in word[i + 1 :]:
                m = next(right)
                lo += shift_mass / m
            else:
                m = B - b
            b += m
    assert (a, b) == (A, B)
    return top_sum - A * mu


def partial(word, x, caps, i):
    # Each variable is divided by at most once along a term of (2).
    # P(t) = (1+t) F(..., x_i*(1+t), ...) is polynomial of degree <= k+1.
    row = []
    for t in range(len(word) + 2):
        y = x.copy()
        y[i] *= 1 + t
        row.append((1 + t) * initial(word, y, caps))
    # Derivative of Newton forward expansion at t=0.
    ans = -row[0]
    for j in range(1, len(row)):
        row = [b - a for a, b in zip(row, row[1:])]
        ans += (-1) ** (j - 1) * row[0] / j
    return ans / x[i]


def check(data, caps):
    best = {}
    for word, x in data.items():
        z = list(map(Q, x))
        val = initial(word, z, caps)
        k = len(word)
        assert val == evaluate(word, z, caps)[0]
        best[k] = min((val, word), best.get(k, (val, word)))
    checked = 0
    for word, x in data.items():
        if len(word) > 6 and best[len(word)][1] != word:
            continue
        z = list(map(Q, x))
        _, g = evaluate(word, z, caps)
        for i, derivative in enumerate(g):
            assert partial(word, z, caps, i) == derivative, (word, i)
            checked += 1
    return len(data), checked


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require Python assertions")
    cases, derivatives = check(json.loads((ROOT / "witnesses.json").read_text()), (1, 1))
    for n, data in json.loads((ROOT / "asymmetric.json").read_text()).items():
        more, extra = check(data, (1, int(n) - 1))
        cases += more
        derivatives += extra
    print(f"{cases} objectives and {derivatives} partial derivatives agree exactly.")
