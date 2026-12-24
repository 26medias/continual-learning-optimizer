"""Exact tests for the local allocation example and the adverse input in section 8."""

from fractions import Fraction as F
from random import Random
from batch import solve
from selection import opt, query, run, selected


def check_learning():
    rng = Random(17193)
    n = 0
    for j in range(200):
        # A signed gradient example. Include p_i=0, unequal ranges and both
        # signs for the proposed direction. Never divide by zero.
        coords = [
            (
                rng.randint(-5, 5),
                rng.randint(-10, 10),
                rng.randint(-6, 6),
                F(rng.randint(1, 8), 8),
            )
            for _ in range(19)
        ]
        coords += [(1, 3, -2, F(1, 2)), (3, -4, 2, F(1))]
        values = [(abs(g * d) * width, F(r, g)) for g, r, d, width in coords if g * d]
        W = sum(w for w, x in values)
        total = sum(w * x for w, x in values)
        for fraction in (F(1, 100), F(1, 4), F(1, 2), F(3, 4), F(99, 100)):
            A = W * fraction
            result = run(
                W,
                total,
                A,
                lambda price: query(values, price),
                [1, 2],
                method="precision",
            )
            current, reference = F(0), F(0)
            for g, r, d, width in coords:
                multiplier = F(1)
                if g * d:
                    score = F(r, g)
                    z = sum(
                        weight for weight, rule in result.mix if selected(rule, score)
                    )
                    multiplier += (1 if g * d > 0 else -1) * width * (z - fraction)
                assert multiplier >= 0
                current += g * d * multiplier
                reference += r * d * multiplier
            assert current == sum(g * d for g, r, d, width in coords)
            assert reference - sum(r * d for g, r, d, width in coords) == result.lower
            assert result.lower <= opt(values, A) <= result.upper
            n += 1
    print("Verified local linear allocation identities", n)


def check_workload():
    data = [(89, -2), (5, 3), (4, 10), (1, 15), (1, 108)]

    def worker(x):
        return query(data, x)

    assert worker(0) == (11, 178)
    assert run(100, 0, 1, worker, [], grid=[F(1, 19)]).lower == F(163, 6)
    assert run(100, 0, 1, worker, [1], method="kelley").lower == 108
    assert (
        run(100, 0, 1, worker, [], grid=solve(F(1, 11), 1)[2][1:-1]).lower
        == opt(data, 1)
        == 108
    )
    print("Verified three policy choices on the adverse input")


if __name__ == "__main__":
    check_learning()
    check_workload()


def measured():
    # Two losses 1/2 ||x+g||^2 and 1/2 ||x+r||^2 at x=0.
    g = (1, -2, 3, 2, -3, -1, 2, 4)
    r = (3, 1, -2, 3, -4, 1, 5, 1)
    d = (2, -1, 1, -1, -2, 1, 3, 1)
    rows = [(abs(a*c), F(b,a)) for a,b,c in zip(g,r,d)]
    W = sum(w for w,_ in rows)
    T = sum(w*v for w,v in rows)
    f = F(1,4)
    trace = []

    def worker(x):
        ans = query(rows,x)
        trace.append((str(x),str(ans[0]),str(ans[1])))
        return ans

    out = run(W,T,W*f,worker,[1],method="kelley")
    v = []
    for (w,s),a,c in zip(rows,g,d):
        z = sum((k for k,rule in out.mix if selected(rule,s)),F(0))
        v.append(c*(1+(1 if a*c>0 else -1)*(z-f)))
    dot = lambda h,p: sum(a*b for a,b in zip(h,p))
    assert dot(g,v)==dot(g,d)
    assert dot(r,v)-dot(r,d)==out.lower
    assert 0<out.lower<=opt(rows,W*f)<=out.upper
    print("Weights",W,T,"prices and replies",trace)
    print('Direction',list(map(str,v)))
    print('Certified, actual optimum, upper',out.lower,opt(rows,W*f),out.upper)
    for p in [d,v]:
        print('Linear and realized decreases',*[str(x) for h in (g,r) for x in
            (dot(h,p),dot(h,p)*F(1,10)-dot(p,p)*F(1,200))])

if __name__ == "__main__":
    measured()
