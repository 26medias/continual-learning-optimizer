"""Exact checks of the nine short-prefix estimates, using the original derivative code."""

from fractions import Fraction as Q
from pathlib import Path
from itertools import product
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "chord"))
from core import tangent, evaluate  # noqa: E402
from crosscheck import initial, partial  # noqa: E402

# Word including the first low step of the suffix, denominator, numerators,
# exact tangent lower bound. Evaluation points need not satisfy the budgets.
ROWS = [
    ("LHL", 12, [11, 11, 7], "65906/5929"),
    ("HLHL", 5, [4, 3, 3, 5], "659/24"),
    ("LHHL", 21, [6, 14, 9, 5], "7513/270"),
    ("HHLHL", 9, [4, 5, 3, 2, 7], "1257/20"),
    ("HLHHL", 14, [4, 4, 8, 3, 4], "40061/512"),
    ("HLLHL", 9, [6, 3, 4, 10, 6], "10249/144"),
    ("LHHHL", 31, [5, 13, 13, 6, 3], "20067547/296595"),
    ("LHLHL", 3, [2, 3, 3, 2, 3], "75"),
    ("LLHHL", 11, [3, 9, 5, 6, 3], "26044/405"),
]


def check():
    expected = {"LHL"} | {
        "".join(p) + "HL"
        for n in (2, 3)
        for p in product("HL", repeat=n)
        if len(set(p)) > 1
    }
    assert {w for w, *_ in ROWS} == expected and len(ROWS) == len(expected)
    for w, den, vec, lb in ROWS:
        z = [Q(num, den) for num in vec]
        caps = Q(1), Q(10, 7) if w == "LHL" else Q(2)
        val, slopes = evaluate(w, z, caps)
        assert max(slopes) <= 0 and val == initial(w, z, caps)
        assert slopes == [partial(w, z, caps, i) for i in range(len(w))]
        assert tangent(w, z, caps) == Q(lb) > {3: Q("11.1"), 4: 27, 5: 62}[len(w)]
        print(w, lb)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    check()
