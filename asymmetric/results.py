"""Generate the tables and check all previously published quota bounds."""

from fractions import Fraction as Q
from pathlib import Path
from multiprocessing import Pool
import csv
from solve import solve, run

ROOT = Path(__file__).resolve().parent
DENOMINATORS = (2, 3, 4, 5, 10, 20, 50, 100, 1000)
MAX_DEPTH = 24


def display(z, up=False, digits=14):
    n = 10**digits
    x = -(-z * n // 1) if up else z * n // 1
    return f"{x // n}.{x % n:0{digits}}"


def limit(T):
    options = {}
    ell = 1
    while Q(3, 2) ** (ell - 1) < T:
        lo, hi = run(ell, T, 128)[:2]
        options[ell] = Q(2**ell, 8) / hi, Q(2**ell, 8) / lo
        ell += 1
    low = max(lower for lower, _ in options.values())
    high = max(u for _, u in options.values())
    assert high - low < Q(1, 10**18)
    return low, high, [j for j, (_, u) in options.items() if u >= low]


def sample(pair):
    T, k = pair
    lo, hi, options, _ = solve(k, Q(1, T), digits=16)
    return T, k, lo, hi, options


def integers(v):
    return " ".join(map(str, v))


def write(name, head, rows):
    with (ROOT / name).open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def checks(data):
    count = 0
    for name in ("bounds.csv", "quotas.csv"):
        with (ROOT.parent / "chord" / name).open() as f:
            for row in csv.DictReader(f):
                T, k = int(row.get("denominator", 2)), int(row["depth"])
                lo, hi, options = data[T, k]
                assert (
                    Q(row["gain_lower"]) <= 1 - hi <= 1 - lo <= Q(row["gain_upper"])
                ), (T, k)
                prev = row.get("worst_reverse_pattern", row.get("witness_pattern"))
                if T == 2 and k == 1:
                    prev = "L"
                assert prev in {"H" * h + "L" * (k - h) for h in options}
                count += 1
    assert count == 36
    print(count, "old intervals and patterns matched")
    for k in (1, 2, 3, 6, 9):
        for n, d in [(1, 3), (2, 7), (1, 1024)]:
            assert solve(k, Q(n, d)) == solve(k, 1 - Q(n, d))
    assert data[3, 2][2] == [0, 1]
    print("Reflection and the 1/3 tie at depth 2 checked")


def main():
    rows = []
    data = {}
    jobs = [(T, k) for k in range(1, MAX_DEPTH + 1) for T in DENOMINATORS]
    with Pool(6) as pool:
        for T, k, lo, hi, options in pool.imap(sample, jobs):
            data[T, k] = lo, hi, options
            rows.append([T, k, integers(options), display(lo), display(hi, True)])
    checks(data)
    write(
        "error.csv",
        ["denominator", "depth", "candidate_h", "error_lower", "error_upper"],
        rows,
    )
    budgets = []
    for T in DENOMINATORS:
        low, high, winners = limit(T)
        stops = []
        for level in [10, 100, 1000, 10000]:
            k = next(k for k in range(1, MAX_DEPTH + 1) if data[T, k][1] <= Q(1, level))
            assert k == 1 or data[T, k - 1][0] > Q(1, level)
            stops.append(k)
        budgets.append(
            [T, *stops, integers(winners), display(low), display(high, True)]
        )
        print(*budgets[-1])
    write(
        "budgets.csv",
        [
            "denominator",
            "90%",
            "99%",
            "99.9%",
            "99.99%",
            "limit_candidate_ell",
            "limit_lower",
            "limit_upper",
        ],
        budgets,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    main()
