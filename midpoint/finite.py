"""Certify the first two reverse words at each depth 4..12.

The certificates are taken from the original data, but no rounded value,
optimizer, or conjectured ranking is trusted.
"""

import csv
import json
from fractions import Fraction as Q
from pathlib import Path
import sys
from itertools import product

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "chord"))
from core import tangent  # noqa: E402
from verify import construct, forward  # noqa: E402


def certify():
    records = json.loads((ROOT.parent / "chord" / "witnesses.json").read_text())
    for k in range(4, 13):
        best = "H" * (k - 2) + "LL"
        second = "H" * (k - 1) + "L"
        lower = {}
        upper = {}
        for suffix in product("HL", repeat=k - 1):
            word = "H" + "".join(suffix)
            x = list(map(Q, records[word]))
            cut = word.count("H")
            assert len(x) == k and min(x) > 0 and max(sum(x[:cut]), sum(x[cut:])) <= 1
            lower[word] = tangent(word, x)
            if word in {best, second}:
                observed, gap, initial = forward(construct(word, x), Q(1), k)
                assert gap == 1 and observed == word
                upper[word] = initial / gap
        rest = min(r for w, r in lower.items() if w not in upper)
        chain = upper[best], lower[second], upper[second], rest
        assert chain[0] < chain[1] <= chain[2] < chain[3]
        # Outward rounding to cents preserves strict separation.
        row = [(-(-x * 100 // 1) if i % 2 == 0 else x * 100 // 1) for i, x in enumerate(chain)]
        assert row[0] < row[1] and row[2] < row[3]
        yield [k, *[f"{x // 100}.{x % 100:02d}" for x in row]]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    rows = list(certify())
    with (ROOT / "finite.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["depth", "winner_upper", "runner_lower", "runner_upper", "all_others_lower"]
        )
        writer.writerows(rows)
    for row in rows:
        print(*row)
