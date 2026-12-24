"""Optional independent nonlinear real arithmetic checks. Requires z3-solver."""

from z3 import Reals, SolverFor, Or, And, Not, unsat

q, s, t, p, c, h, r, x, y, u, z, d, a, b = Reals("q s t p c h r x y u z d a b")
count = 0


def prove(label, hypotheses, goal):
    global count
    check = SolverFor("QF_NRA")
    check.set(timeout=30000)
    check.add(*hypotheses, Not(goal))
    out = check.check()
    if out != unsat:
        print(
            label, out, check.model() if str(out) == "sat" else check.reason_unknown()
        )
        raise AssertionError(label)
    count += 1
    print("proved", label, flush=True)


# At any height H>=t the ratio is minimized at t or P. The ratio is an
# increasing affine function above P, and affine in 1/H below P.
domain = [0 <= s, s < t, t <= 1, p >= s, p > 0, p <= 1, c >= 0, h >= t, r >= 0]
tests = [p + c * s >= r * (1 + c) * t, p + c * (s + p - t) >= r * (1 + c) * p]
prove(
    "both endpoints when P>=t",
    domain + [p >= t] + tests,
    And(
        Or(h < p, p + c * (s + h - t) >= r * (1 + c) * p),
        Or(h > p, p + c * (s + h - t) >= r * (1 + c) * h),
    ),
)
prove(
    "right endpoint when P<=t",
    domain + [p <= t, p + c * s >= r * (1 + c) * p],
    p + c * (s + h - t) >= r * (1 + c) * p,
)
# P is held fixed as c increases to the maximum. After eliminating c:
prove(
    "saturate the slope",
    [c >= 0, c <= x, y <= p],
    (p + c * y) * (1 + x) >= (p + x * y) * (1 + c),
)
prove(
    "quadratic maximum to left of vertex",
    [s >= 0, p >= 0, p <= x, 2 * x <= 1 + s],
    p * (1 - p + s) <= x * (1 - x + s),
)
prove(
    "quadratic maximum to right of vertex",
    [s >= 0, x <= p, 2 * x >= 1 + s],
    p * (1 - p + s) <= x * (1 - x + s),
)
prove(
    "H=P branch rises",
    [0 < s, s <= x, x <= p, p <= 1],
    (1 - p) * x * (1 - x + s) <= (1 - x) * p * (1 - p + s),
)
prove(
    "H=t branch rises",
    [0 < s, s <= x, x <= p, p <= 1, t > 0],
    t * (1 - p + s) <= t * (1 - x + s),
)
prove(
    "zero price branch",
    [
        q > 0,
        0 < t,
        t <= 1,
        h >= t,
        1 >= r * t * (1 + q),
        1 + q * (1 - t) >= r * (1 + q),
    ],
    Or(
        And(h <= 1, 1 + q * (h - t) >= r * h * (1 + q)),
        And(h >= 1, 1 + q * (h - t) >= r * (1 + q)),
    ),
)
# Two queries and the change of branch.
prove(
    "two-query clipping threshold",
    [0 < a, a <= 1 / 2, t * (2 - a) == a],
    And((2 - a) * a * t <= a, (2 - a) * a <= 1 - (1 - a) * t),
)
prove(
    "small quota balance",
    [x > 0, 2 * x <= 1, t * (2 - x) == x],
    And(
        4 * t == (2 * x - x * x) * (1 + t) ** 2,
        (2 * x - x * x) * t == x * x,
        2 * x - x * x <= 1 - (1 - x * x) * t,
    ),
)
prove(
    "cubic branch",
    [4 * a >= 1, 2 * a <= 1, t > 0, t < 1, (1 - t) ** 2 == (1 - a) * t * (1 + t) ** 2],
    And(4 * t * t <= a * (1 + t) ** 2, 4 * t == (1 - (1 - a) * t) * (1 + t) ** 2),
)
prove(
    "negative branch curvature",
    [0 < d, d < 1, c >= 0, c * d <= 1],
    4 * d * (1 + c) * (1 - c * d) <= (1 + d) ** 2,
)
prove(
    "single price contraction",
    [0 < s, s <= 1, 4 * s >= 1, 3 * t == 2 * s + 1],
    And(t * t <= s, t**3 >= s**2),
)
# Adaptive lower bound. New line passes through (u,p), new slope -c.
prove(
    "unclipped crossing",
    [0 <= u, u <= x, x < p, 0 < d, d < 1, c * (x - u) == (1 - d) * p, c >= 0],
    (p + c * u) * (1 - d) <= x * (1 + c),
)
prove(
    "child separation",
    [a >= 0, 6 * a >= 1, 3 * a <= 2, 8 * d >= 1, 6 * d <= 1],
    And(8 * d >= a, d <= a),
)
print("unsatisfiable negations", count)
