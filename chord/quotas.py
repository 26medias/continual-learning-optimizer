"""All orientations for three asymmetric quotas. No external package needed for verification."""

import csv
import json
import sys
from itertools import product
from fractions import Fraction as Q
from core import groups, tangent
from verify import ROOT, construct, forward, print_decimal

TOTALS = [5, 20, 100]
DEPTH = 8


def patterns():
    for k in range(1, DEPTH + 1):
        for seq in product("HL", repeat=k):
            yield "".join(seq)


def propose():
    from find import candidate

    data = {}
    for n in TOTALS:
        data[n] = {s: list(map(str, candidate(s, (1, n - 1)))) for s in patterns()}
    (ROOT / "asymmetric.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")


def check():
    data = json.loads((ROOT / "asymmetric.json").read_text())
    for n in TOTALS:
        caps = (Q(1), Q(n - 1))
        records = data[str(n)]
        assert len(records) == 2 ** (DEPTH + 1) - 2
        for k in range(1, DEPTH + 1):
            rows = []
            for s in patterns():
                if len(s) != k:
                    continue
                x = list(map(Q, records[s]))
                assert len(x) == k and min(x) > 0
                assert all(sum(x[i] for i in g) <= cap for cap, g in zip(caps, groups(s)))
                rows.append((tangent(s, x, caps), s, x))
            lb, s, x = min(rows)
            order, gap, initial = forward(construct(s, x, caps), Q(1), k)
            assert order == s and gap == 1 and 1 < lb <= initial
            lo, hi = 1 - 1 / lb, 1 - 1 / initial
            if k <= 2:
                answer = Q(1, n) if k == 1 else min(Q(3, 4), Q(4 * n, (1 + n) ** 2))
                assert lo <= answer <= hi
            digits = 9
            assert hi - lo < Q(1, 10**8), (n, k, s, float(hi - lo))
            result = [
                n,
                k,
                s,
                print_decimal(lo * 10**digits // 1, digits),
                print_decimal(-(-hi * 10**digits // 1), digits),
            ]
            print(*result)
            yield result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require Python assertions")
    if "--propose" in sys.argv:
        propose()
    rows = list(check())
    with (ROOT / "quotas.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["denominator", "depth", "witness_pattern", "gain_lower", "gain_upper"])
        writer.writerows(rows)
