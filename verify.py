"""Check optimality, feasibility and the sharp approximation ratio against an independent LP."""

import numpy as np
import torch
from scipy.optimize import linprog
from slope import rates, steer
import json
from pathlib import Path


def audit():
    rng = np.random.default_rng(3965)
    count = 0
    worst = 1.0
    exact_error = 0.0
    gap = 0.0
    for n in [1, 2, 3, 7, 16, 31, 127, 512]:
        for i in range(60):
            p, c = rng.normal(size=(2, n))
            if i < 12:
                p = rng.integers(-2, 3, n).astype("d")
                c = rng.integers(-2, 3, n).astype("d")
            if i == 12:
                p *= 0
            if i == 13:
                c *= 0
            if i == 14:
                c = 3 * p
            if i == 15:
                p[: n // 2] = 0
            if i > 40:
                p *= 10 ** rng.uniform(-2, 2, n)
            lp = linprog(-c, A_eq=p[None], b_eq=[0.0], bounds=(-1.0, 1.0), method="highs")
            assert lp.success
            optimum = -lp.fun
            for mode in ["fast", "exact"] + (["pair"] if n == 2 else []):
                z = rates(torch.tensor(p), torch.tensor(c), mode).numpy()
                gap = max(gap, abs(z @ p))
                assert abs(z @ p) < 1e-9 and abs(z).max() <= 1 + 1e-12
                if mode != "fast":
                    exact_error = max(exact_error, abs(z @ c - optimum))
                    assert abs(z @ c - optimum) < 1e-7
                else:
                    assert z @ c >= 0.5 * optimum - 1e-8 and z @ c <= optimum + 1e-8
                    if optimum > 1e-7:
                        worst = min(worst, (z @ c) / optimum)
            count += 1
    adversarial = []
    for n in (4, 16, 64, 256, 1024, 4096):
        p = torch.ones(n, dtype=torch.float64)
        c = p / n**3
        c[0] = 1
        c[1] = -1 - (n - 2) / n**3
        ratio = float((rates(p, c) * c).sum() / (rates(p, c, "exact") * c).sum())
        adversarial.append([n, ratio])
        assert 0.5 <= ratio <= 0.501 + 1 / n
    torch.manual_seed(447)
    g, r, d = torch.randn(3, 2048, 256, dtype=torch.float64)
    d[:100, :10] = 0
    z = steer(g, r, d) - d
    assert ((z * g).sum(1).abs() < 1e-10).all() and ((z * r).sum(1) >= -1e-10).all()
    result = dict(
        independent_LPs=count,
        max_constraint_error=gap,
        max_optimum_error=exact_error,
        lowest_positive_LP_ratio=worst,
        sharpness=adversarial,
    )
    Path("results/audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


if __name__ == "__main__":
    audit()
