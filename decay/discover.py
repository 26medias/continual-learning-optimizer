"""Optional floating-point search. All claims depend only on check.py and graph.txt."""

from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from check import read_graph, construct, verify


def seed():
    # Compute the best attainable left-edge scale for each cut and vertex pair.
    means = [0.25, 0.33, 0.41, 0.5, 0.59, 0.67, 0.75]
    quotas = [0.02, 0.06, 0.14, 0.25, 0.35, 0.5, 0.65, 0.75, 0.86, 0.94, 0.98]
    states = np.array([(m, p) for m in means for p in quotas])
    m, p = states.T
    cuts = np.linspace(1 / 102, 1 - 1 / 102, 101)
    M, P = m[:, None, None], p[:, None, None]
    u, v = m[None, :, None], p[None, :, None]
    masses = np.minimum(P / v, (1 - P) / (1 - v)) * np.linspace(1 / 36, 1, 36)
    high_mass = P - masses * v
    cap = M / (P + masses * (u - v))
    denom = 1 - P + masses * (v - u)
    scales = []
    indices = []
    for x in cuts:
        scale = masses * np.minimum(
            np.minimum(x, cap), (x + high_mass * (1 - x) - M) / denom
        )
        scales.append(scale.max(2))
        indices.append(scale.argmax(2))
    scales = np.stack(scales).clip(min=0)
    # Reflection gives the other branch for this centrally symmetric grid.
    rev = np.arange(len(states))[::-1]
    weights = np.minimum(m, p) - m * p
    for _ in range(200):
        left = (scales * weights[None, None, :]).max(2)
        worst = np.minimum(left, left[::-1, rev])
        cuts_idx = worst.argmax(0)
        best = worst[cuts_idx, np.arange(len(states))]
        assert np.all(best > 0)
        ratios = best / weights
        weights = np.sqrt(weights * best)
        weights /= weights.max()
        if np.ptp(ratios) < 1e-9:
            break

    edges = (scales[cuts_idx, np.arange(len(states))] * weights).argmax(1)
    active = {len(states) // 2}
    while True:
        reach = active | set(edges[list(active)]) | set(rev[list(active)])
        if reach == active:
            break
        active = reach
    ids = sorted(active)
    j = cuts_idx[ids]
    k = len(ids) // 2
    chosen = np.stack(indices)[j, ids, edges[ids]]
    mass = masses[ids, edges[ids], chosen]
    targets = np.array([ids.index(edges[i]) for i in ids])
    initial = np.r_[m[ids[:k]], p[ids[:k]], weights[ids[:k]], cuts[j[:k]], mass, 0.24]
    return targets, initial


def refine(targets, initial):
    n = len(targets)
    k = n // 2

    def both(t):
        return np.r_[t, 0.5, 1 - t[::-1]]

    def unpack(y):
        m, p, f, x = np.split(y[: 4 * k], 4)
        return both(m), both(p), np.r_[f, 1, f[::-1]], both(x), y[4 * k : -1], y[-1]

    def constraints(y):
        m, p, f, x, r, rho = unpack(y)
        q = 1 - p
        w = rho * f / f[targets] / r
        s = p - r * p[targets]
        t = q - r * q[targets]
        lo = w * (p + r * (m[targets] - p[targets]))
        hi = x + s * (1 - x) - w * (q + r * (p[targets] - m[targets]))
        return np.r_[s, t, x - w, m - lo, hi - m] - 2e-7

    box = (
        [(0.0001, 0.99999)] * (k * 2)
        + [(0.01, 2.5)] * k
        + [(0.0001, 0.99999)] * (k + n)
        + [(0.22, 0.35)]
    )
    sol = minimize(
        lambda y: -y[-1],
        initial,
        bounds=box,
        constraints={"type": "ineq", "fun": constraints},
        method="SLSQP",
        options={"maxiter": 240, "ftol": 1e-11},
    )
    print(sol.message, "candidate factor", sol.x[-1])
    return np.array(unpack(sol.x)[:-1] + (targets,)).T


if __name__ == "__main__":
    out = Path("candidate.txt")
    rows = refine(*seed())
    np.savetxt(
        out,
        rows,
        fmt=["%.9f"] * 5 + ["%d"],
        header="mean quota potential cut mass left",
        comments="",
    )
    states = read_graph(out)
    verify(states, construct(states))
    print("Candidate passed exact verification at 0.29385")
