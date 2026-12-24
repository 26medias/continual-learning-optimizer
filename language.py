"""Two-direction byte transfer. Fixed data, independent initializations, paired minibatches."""

import os

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
from pathlib import Path
from urllib.request import urlopen
import argparse
import hashlib
import time
import math
import json
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from slope import steer, divide

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "results"
CACHE = ROOT / "scratch"
T, D, H = 96, 96, 4
METHODS = ["plain", "mix20", "mix50", "project", "orthogonal", "fast", "exact", "reverse"]
STEPS = [0, 8, 24, 48, 96]
SEEDS = list(range(1131, 1139))


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.n1 = nn.RMSNorm(D, eps=1e-5)
        self.n2 = nn.RMSNorm(D, eps=1e-5)
        self.qkv = nn.Linear(D, 3 * D, bias=False)
        self.proj = nn.Linear(D, D, bias=False)
        self.gate = nn.Linear(D, 512, bias=False)
        self.down = nn.Linear(256, D, bias=False)

    def forward(self, x):
        q, k, v = (
            self.qkv(self.n1(x)).reshape(len(x), T, 3, H, D // H).permute(2, 0, 3, 1, 4).unbind(0)
        )
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.proj(y.transpose(1, 2).reshape(len(x), T, D))
        a, b = self.gate(self.n2(x)).chunk(2, dim=-1)
        return x + self.down(F.silu(a) * b)


class Writer(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb = nn.Embedding(256, D)
        self.pos = nn.Parameter(torch.randn(T, D) * 0.10)
        self.blocks = nn.Sequential(Block(), Block())
        self.norm = nn.RMSNorm(D, eps=1e-5)
        self.read = nn.Linear(D, 256, bias=False)

    def forward(self, xy):
        x = self.emb(xy[:, :-1]) + self.pos
        logits = self.read(self.norm(self.blocks(x)))
        return F.cross_entropy(logits.flatten(0, 1), xy[:, 1:].reshape(-1))


def book(number, device):
    path = DATA / f"pg{number}.txt"
    if not path.exists():
        url = f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt"
        with urlopen(url, timeout=40) as r:
            path.write_bytes(r.read())
    raw = path.read_bytes()
    expected = {
        Path(f).name: h
        for h, f in [s.split() for s in (ROOT / "sources.sha256").read_text().splitlines()]
    }
    if hashlib.sha256(raw).hexdigest() != expected[path.name]:
        raise ValueError("Source changed: " + path.name)
    body = (
        raw.replace(b"\r\n", b"\n")
        .split(b"*** START OF THE PROJECT GUTENBERG EBOOK", 1)[1]
        .split(b"\n", 1)[1]
        .split(b"*** END OF THE PROJECT GUTENBERG EBOOK", 1)[0]
        .strip()
    )
    x = torch.as_tensor(np.frombuffer(body, np.uint8).copy(), device=device, dtype=torch.long)
    start = int(0.90 * len(x))
    test = x[start : start + ((len(x) - start - 1) // T) * T + 1].unfold(0, T + 1, T).contiguous()
    return x[: int(0.85 * len(x))], test


def batches(x, rng, shape):
    idx = rng.integers(len(x) - T, size=shape)
    return x[torch.tensor(idx, device=x.device)[..., None] + torch.arange(T + 1, device=x.device)]


def pair(seed, direction, books):
    a, b = books[direction], books[1 - direction]
    rng = np.random.default_rng(seed * 20 + direction)
    pre = batches(a[0], rng, (640, 16))
    new = batches(b[0], rng, (96, 16))
    memory = batches(a[0], rng, (32,))
    old = memory[
        torch.tensor(
            np.stack([rng.choice(32, size=16, replace=False) for _ in range(96)]),
            device=memory.device,
        )
    ]
    return pre, new, old, a[1], b[1]


def pretrain(net, data):
    opt = torch.optim.AdamW(
        net.parameters(), lr=0.001, betas=(0.9, 0.99), weight_decay=0.01, fused=True
    )
    for xy in data:
        opt.zero_grad(set_to_none=True)
        net(xy).backward()
        opt.step()


@torch.no_grad()
def test(net, data):
    return float(sum(net(x) * len(x) for x in data.split(64)) / (len(data) * math.log(2)))


def grads(net, x):
    net.zero_grad(set_to_none=True)
    loss = net(x)
    loss.backward()
    return loss.detach(), torch.cat([p.grad.view(-1) for p in net.parameters()])


def direction_rule(d, g, r, method, radius=0.8):
    if method in ["plain", "mix20", "mix50"] or method.startswith("replay-"):
        return d
    if method in ["two", "three", "two-mix05"]:
        from pivots import pivots

        def part(a):
            return F.pad(a, (0, (-a.numel()) % 128)).view(-1, 128)

        z = pivots(part(g * d), part(r * d), passes=3 if method == "three" else 2)
        return d * (1 + radius * z.flatten()[: d.numel()])
    if method == "project":
        return d - r * divide(torch.dot(d, r).clamp_max(0), torch.dot(r, r))
    mode = "exact" if method == "exact" else "fast"

    def blocks(x):
        return F.pad(x, (0, (-x.numel()) % 128)).view(-1, 128)

    z = steer(blocks(g), blocks(r), blocks(d), radius, mode).view(-1)[: d.numel()]
    if method == "orthogonal":
        q = r - g * divide(torch.dot(g, r), torch.dot(g, g))
        return d + q * divide((z - d).norm(), q.norm())
    if method == "reverse":
        return 2 * d - z
    if method not in ("fast", "exact"):
        raise ValueError(method)
    return z


def adapt(net, method, new, old, ta, tb):
    record = {}
    params = list(net.parameters())
    counts = [p.numel() for p in params]
    n = sum(counts)
    m = torch.zeros(n, device=new.device)
    v = torch.zeros_like(m)
    ratio = {"mix20": 0.2, "mix50": 0.5, "two-mix05": 0.05}.get(method, 0.0)
    if method.startswith("replay-"):
        ratio = float(method.split("-")[-1]) / 100
    audit = []
    # CUDA events include the same diagnostic reductions on every arm.
    events = []
    record[0] = [test(net, ta), test(net, tb)]
    for t, (x, y) in enumerate(zip(new, old), 1):
        start, end = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        start.record()
        _, r = grads(net, y)
        _, g = grads(net, x)
        h = torch.lerp(g, r, ratio) if ratio else g
        m.lerp_(h, 0.1)
        v.mul_(0.99).addcmul_(h, h, value=0.01)
        d = (m / (1 - 0.9**t)) / ((v / (1 - 0.99**t)).sqrt() + 1e-8)
        upd = direction_rule(d, g, r, method)
        offset = upd - d
        audit.append(
            torch.stack(
                [
                    torch.dot(g, offset),
                    torch.dot(r, offset),
                    torch.dot(g, d),
                    torch.dot(r, d),
                    offset.norm(),
                    d.norm(),
                    g.norm(),
                    r.norm(),
                ]
            )
        )
        with torch.no_grad():
            torch._foreach_mul_(params, 1 - 0.0005 * 0.01)
            torch._foreach_add_(
                params, [a.view_as(p) for p, a in zip(params, upd.split(counts))], alpha=-0.0005
            )
        end.record()
        events.append((start, end))
        if t in STEPS:
            record[t] = [test(net, ta), test(net, tb)]
    assert np.isfinite(list(record.values())).all()
    return dict(
        scores=record,
        diagnostics=torch.stack(audit).cpu().numpy().tolist(),
        ms=[a.elapsed_time(b) for a, b in events],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=len(SEEDS))
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    torch.backends.cuda.matmul.allow_tf32 = False
    for folder in [CACHE, OUT, DATA]:
        folder.mkdir(exist_ok=True)
    books = [book(i, "cuda") for i in [1342, 5097]]
    print(
        "params",
        sum(a.numel() for a in Writer().parameters()),
        "sets",
        [(len(a), len(b)) for a, b in books],
        flush=True,
    )
    start = time.time()
    for seed in SEEDS[: args.limit]:
        for direct in [0, 1]:
            path = OUT / f"run-{seed}-{direct}.json"
            if args.resume and path.exists():
                continue
            torch.manual_seed(seed)
            net = Writer().cuda()
            pre, new, old, ta, tb = pair(seed, direct, books)
            pretrain(net, pre)
            base = {k: v.clone() for k, v in net.state_dict().items()}
            torch.save(base, CACHE / f"model-{seed}-{direct}.pt")
            print("trained", seed, direct, round(time.time() - start, 2), flush=True)
            reports = {}
            for method in np.random.default_rng(seed * 13 + direct).permutation(METHODS):
                net.load_state_dict(base)
                trial = adapt(net, str(method), new, old, ta, tb)
                print(
                    seed,
                    direct,
                    method,
                    np.round(trial["scores"][96], 4),
                    round(time.time() - start, 2),
                    flush=True,
                )
                reports[str(method)] = trial
            assert len({tuple(x["scores"][0]) for x in reports.values()}) == 1
            path.write_text(json.dumps(reports, allow_nan=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
