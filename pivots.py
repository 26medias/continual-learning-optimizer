"""Mean-pivot solver. One block per final dimension. Does not sort or divide by individual p."""

import torch
from slope import divide


@torch.no_grad()
def pivots(p, c, passes=2):
    if passes < 1:
        raise ValueError("use at least one pass")
    v = p.sign()
    w = p.abs()
    y = c * v
    active = w > 0
    quota = w.sum(-1, keepdim=True) * 0.5
    chosen = torch.zeros_like(active)
    for _ in range(passes):
        mass = (w * active).sum(-1, keepdim=True)
        mu = divide((y * active).sum(-1, keepdim=True), mass)
        high = active & (y >= w * mu)
        heavy = (w * high).sum(-1, keepdim=True)
        keep_high = heavy >= quota
        chosen = chosen | (high & ~keep_high)
        quota = torch.where(keep_high, quota, quota - heavy)
        active = torch.where(keep_high, high, active & ~high)
    share = divide(quota, (w * active).sum(-1, keepdim=True)).clamp(0, 1)
    amount = chosen.to(w.dtype) + share * active
    return torch.where(p == 0, c.sign(), v * (2 * amount - 1))
