"""Test off-grid quotas by enumerating both orientations without using the structure theorem."""

from fractions import Fraction as Q
from itertools import product
from multiprocessing import Pool
from pathlib import Path
import csv
import sys

from solve import solve

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "chord"))
from find import candidate  # noqa: E402
from core import tangent, groups  # noqa: E402
from verify import construct, forward  # noqa: E402

CASES = [(9, Q(7, 19)), (9, Q(2, 7)), (9, Q(3, 23)), (10, Q(1, 37)), (10, Q(1, 1024))]


def certify(job):
    word, quota = job
    caps = (Q(quota.numerator), Q(quota.denominator - quota.numerator))
    x = candidate(word, tuple(map(int, caps)))
    assert len(x) == len(word) and min(x) > 0
    assert all(sum(x[i] for i in g) <= cap for cap, g in zip(caps, groups(word)))
    return tangent(word, x, caps), word, x


def test(pool, k, quota):
    jobs = (("".join(cs), quota) for cs in product("HL", repeat=k))
    results = sorted(pool.imap_unordered(certify, jobs, chunksize=8))
    assert len(results) == 2**k
    lb, word, x = results[0]
    caps = (Q(quota.numerator), Q(quota.denominator - quota.numerator))
    seen, gap, init = forward(construct(word, x, caps), caps[0], k)
    assert seen == word and gap == 1 and lb <= init < results[1][0]
    lo, hi, winners, _ = solve(k, quota, digits=15)
    assert len(winners) == 1 and word == "H" * winners[0] + "L" * (k - winners[0])
    assert 1 / init <= lo <= hi <= 1 / lb
    assert 1 / lb - 1 / init < Q(1, 10**6)
    row = [
        str(quota),
        k,
        len(results),
        word,
        *[f"{float(x):.14f}" for x in (1 / init, lo, 1 / lb)],
    ]
    print(*row, flush=True)
    return row


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    with Pool(6) as pool:
        rows = [test(pool, k, quota) for k, quota in CASES]
    with (ROOT / "challenge.csv").open("w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "quota",
                "k",
                "paths",
                "worst_reverse",
                "replay_display",
                "solver_display",
                "tangent_display",
            ]
        )
        writer.writerows(rows)
