"""Make both TeX tables from outward-rounded rational intervals."""

import csv
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parent

with (ROOT / "bounds.csv").open() as f, (ROOT / "bounds-table.tex").open("w") as out:
    for row in csv.DictReader(f):
        k, n, s, lo, hi = row.values()
        assert D(hi) - D(lo) == D("1e-14")
        print(k, n, r"$\word{" + s + "}$", lo, hi + r"\\", sep=" & ", file=out)

with (ROOT / "quotas.csv").open() as f, (ROOT / "quotas-table.tex").open("w") as out:
    rows = list(csv.DictReader(f))
    for den in ["5", "20", "100"]:
        values = [str(100 // int(den)) + r"\%"]
        for row in rows:
            if row["denominator"] == den:
                lo, hi = (D(row[key]) for key in ["gain_lower", "gain_upper"])
                assert hi - lo < D("1e-8")
                assert f"{100 * lo:.2f}" == f"{100 * hi:.2f}"
                values.append(f"{100 * lo:.2f}")
        assert len(values) == 9
        print(" & ".join(values) + r"\\", file=out)
