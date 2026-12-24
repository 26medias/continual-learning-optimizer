"""Constrained learning-rate changes. Tensors are independent blocks on the last axis.

g: current loss gradient. r: reference loss gradient.
d: proposed displacement to SUBTRACT (can include the learning rate and optimizer state).
"""

import torch


def divide(num, den):
    return num / torch.where(den == 0, torch.ones_like(den), den)


def rates(p, c, mode="fast"):
    """Return relative perturbations at unit radius for blockwise objective c and constraint p."""
    if mode == "pair":
        if p.shape[-1] != 2:
            raise ValueError("two entries per pair")
        x, y = p.unbind(-1)
        h = torch.stack([y, -x], -1)
        mag = p.abs().amax(-1, keepdim=True)
        unit = divide(h, mag)
        z = unit * (unit * c).sum(-1, keepdim=True).sign()
        return torch.where(mag == 0, c.sign(), z)
    if mode == "exact":
        # A weighted median gives the minimum absolute residual, then ties absorb the imbalance.
        weight = p.abs()
        ratio = torch.where(weight > 0, divide(c, p), torch.zeros_like(p))
        val, idx = torch.sort(ratio, dim=-1, stable=True)
        accum = weight.gather(-1, idx).cumsum(-1)
        j = (accum < 0.5 * accum[..., -1:]).sum(-1, keepdim=True).clamp_max(p.shape[-1] - 1)
        median = val.gather(-1, j)
        tied = (ratio == median) & (weight > 0)
        z = torch.where(weight == 0, c.sign(), p.sign() * (ratio - median).sign())
        corr = divide((p * z).sum(-1, keepdim=True), (weight * tied).sum(-1, keepdim=True))
        return torch.where(tied, -corr.clamp(-1, 1) * p.sign(), z)
    if mode != "fast":
        raise ValueError(mode)
    v = p.sign()
    den = p.abs().sum(-1, keepdim=True)
    alpha = divide((v * c).sum(-1, keepdim=True), den)
    s = (c - alpha * p).sign()
    beta = divide((p * s).sum(-1, keepdim=True), den)
    # At p_i=0, any value is feasible. Choose the optimal one.
    return torch.where(p == 0, c.sign(), (s - beta * v) / (1 + beta.abs()))


@torch.no_grad()
def steer(g, r, d, radius=0.8, mode="fast"):
    """Return the adjusted update, without mutating the inputs. Last dimension = one block."""
    if not 0 <= radius <= 1:
        raise ValueError("radius must be in [0,1]")
    if g.shape != r.shape or g.shape != d.shape or g.ndim == 0 or not g.shape[-1]:
        raise ValueError("need aligned nonempty blocks")
    dtype = torch.float64 if d.dtype == torch.float64 else torch.float32
    x = d.to(dtype)
    return (x * (1 + radius * rates(g.to(dtype) * x, r.to(dtype) * x, mode))).to(d.dtype)
