"""An integer-only midpoint solver for k>=4. No optimizer or enumeration."""

from fractions import Fraction as Q
from pathlib import Path
import csv


def minors(n, p, q):
    """At c=p/q return q^n, q^(n-1) D_(n-1), q^n D_n or None past the first pole."""
    older, prev = 1, q
    pq = p * q
    for _ in range(2, n + 1):
        older, prev = prev, q * prev - pq * older
        if prev <= 0:
            return None
    return q**n, older, prev


def below(n, p, q):
    data = minors(n, p, q)
    if data is None:
        return False
    scale, prev, d = data
    # Compare D_n / (c D_{n-1}) against 1 - D_n/((1-2D_n)(2-3D_n)).
    if scale <= 3 * d:
        return True
    f = (scale - 2 * d) * (2 * scale - 3 * d)
    return d * f > p * prev * (f - d * scale)


def bracket(k, bits=96):
    """Isolate the parameter to one dyadic grid cell. n=k-1."""
    if k < 4 or bits < 4:
        raise ValueError("k>=4 and bits>=4 required")
    n = k - 1
    # At 1/4 the stationary right side is smaller. At 1/2 a minor is nonpositive.
    p, q = 1, 4
    for _ in range(bits - 2):
        p, q = 2 * p, 2 * q
        if below(n, p + 1, q):
            p += 1
    return p, p + 1, q


def error_bound(n, cp, rp, q):
    """A rational bound on 1/(S(c) Psi(R)), returned as two integers.

    Use lower c and upper R for a lower bound and vice versa.
    """
    c_data = minors(n, cp, q)
    r_data = minors(n, rp, q)
    if not (c_data and r_data):
        raise ArithmeticError("Increase bits to separate the pole")
    scale, _, d = r_data
    if scale <= 3 * d:
        raise ArithmeticError("Increase bits to separate R=3")
    prev = c_data[1]
    # S = D_{n-1}^2 / c^(n-1).  1/Psi = D_n(1-2 D_n)/(2-3 D_n).
    return (cp * q) ** (n - 1) * d * (scale - 2 * d), prev**2 * scale * (2 * scale - 3 * d)


def bounds(k, bits=96):
    lp, hp, q = bracket(k, bits)
    lo, hi = error_bound(k - 1, lp, hp, q), error_bound(k - 1, hp, lp, q)
    if lo[0] * hi[1] > hi[0] * lo[1]:
        raise ArithmeticError("Reversed interval endpoints")
    return lo, hi


def decimal_bounds(k, digits=14, bits=96):
    (a, b), (c, d) = bounds(k, bits)
    factor = (2**k) * 10**digits
    lo = a * factor // b
    hi = (c * factor + d - 1) // d
    if not 0 < hi - lo <= 2:
        raise ArithmeticError("increase bits or reduce digits")

    def fmt(z):
        return f"{z // 10**digits}.{z % 10**digits:0{digits}}"

    return fmt(lo), fmt(hi)


def compare():
    with (Path(__file__).resolve().parents[1] / "chord" / "bounds.csv").open() as stream:
        for row in csv.DictReader(stream):
            k = int(row["depth"])
            if k < 4:
                continue
            (a, b), (c, d) = bounds(k)
            lower, upper = Q(row["gain_lower"]), Q(row["gain_upper"])
            assert lower <= 1 - Q(c, d) <= 1 - Q(a, b) <= upper
            print("Matches path certificate at k =", k)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require Python assertions")
    compare()
    depths = [*range(4, 17), 20, 24, 32, 48, 64, 96, 128, 256, 512, 1024]
    data = []
    for k in depths:
        row = (k, *decimal_bounds(k))
        data.append(row)
        print(*row, flush=True)
    with Path(__file__).with_name("scaled.csv").open("w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["depth", "2^k_error_lower", "2^k_error_upper"])
        writer.writerows(data)

    with Path(__file__).with_name("table.tex").open("w") as tex:
        for k, lo, hi in data:
            if k in (4, 8, 12, 13, 16, 32, 64, 128, 1024):
                print(f"{k} & {lo} & {hi}" + r"\\", file=tex)
