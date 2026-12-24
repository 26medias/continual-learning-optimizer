"""Independent cross-check with original and permuted MNIST. See VISION.md."""

import csv
import json
import sys
from language import OUT, DATA, direction_rule, np, torch, nn, F

SEEDS = range(5151, 5159)
METHODS = ["plain", "fast", "two", "exact", "orthogonal"] + [
    f"replay-{p}" for p in [5, 7.5, 10, 20, 30, 50]
]


def images(train):
    from torchvision.datasets import MNIST

    data = MNIST(DATA, train=train, download=True)
    return data.data.cuda().view(-1, 784).float() / 255, data.targets.cuda()


@torch.no_grad()
def evaluate(net, a, b, y):
    result = []
    for x in [a, b]:
        prediction = net(x)
        result.extend([F.cross_entropy(prediction, y), (prediction.argmax(-1) == y).float().mean()])
    return torch.stack(result).tolist()


def gradient(net, x, y):
    net.zero_grad(set_to_none=True)
    F.cross_entropy(net(x), y).backward()
    return torch.cat([p.grad.reshape(-1) for p in net.parameters()])


def trial(net, method, old, new, y, new_indices, old_indices):
    params = list(net.parameters())
    sizes = [p.numel() for p in params]
    m = torch.zeros(sum(sizes), device=y.device)
    v = torch.zeros_like(m)
    fraction = float(method.split("-")[1]) / 100 if method.startswith("replay-") else 0
    for t, (a, b) in enumerate(zip(old_indices, new_indices), 1):
        r = gradient(net, old[a], y[a])
        g = gradient(net, new[b], y[b])
        h = torch.lerp(g, r, fraction) if fraction else g
        m.lerp_(h, 0.1)
        v.mul_(0.99).addcmul_(h, h, value=0.01)
        d = (m / (1 - 0.9**t)) / ((v / (1 - 0.99**t)).sqrt() + 1e-8)
        update = direction_rule(d, g, r, method)
        with torch.no_grad():
            torch._foreach_mul_(params, 1 - 0.0005 * 0.01)
            torch._foreach_add_(
                params, [z.view_as(p) for p, z in zip(params, update.split(sizes))], alpha=-0.0005
            )


def prepared(seeds):
    """Yield each pretrained network, its snapshot, data and paired RNG at the switch."""
    x, y = images(True)
    test, labels = images(False)
    for seed in seeds:
        perm = torch.as_tensor(np.random.default_rng(seed).permutation(784), device=y.device)
        domains = x, x[:, perm]
        tests = test, test[:, perm]
        for side in range(2):
            rng = np.random.default_rng(2 * seed + side)
            torch.manual_seed(seed)
            old, new = domains[side], domains[1 - side]
            net = nn.Sequential(
                nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 256), nn.ReLU(), nn.Linear(256, 10)
            ).cuda()
            opt = torch.optim.AdamW(
                net.parameters(), lr=0.001, betas=(0.9, 0.99), weight_decay=0.01, fused=True
            )
            for batch in torch.as_tensor(rng.integers(len(x), size=(640, 64)), device=y.device):
                opt.zero_grad(set_to_none=True)
                F.cross_entropy(net(old[batch]), y[batch]).backward()
                opt.step()
            base = {k: v.clone() for k, v in net.state_dict().items()}
            yield seed, side, net, base, old, new, y, (tests[side], tests[1 - side], labels), rng


def bank_indices(rng, y):
    """64 of 128 old images per batch and an independent new minibatch."""
    memory = rng.choice(len(y), 128, replace=False)
    oi = np.stack([rng.choice(memory, 64, replace=False) for _ in range(96)])
    oi = torch.as_tensor(oi, device=y.device)
    ni = torch.as_tensor(rng.integers(len(y), size=(96, 64)), device=y.device)
    return oi, ni


def run():
    torch.set_num_threads(4)
    torch.backends.cuda.matmul.allow_tf32 = False
    results = []
    for seed, side, net, base, old, new, y, inputs, rng in prepared(SEEDS):
        if side == 0:
            pair = []
        oi, ni = bank_indices(rng, y)
        scores = {"switch": evaluate(net, *inputs)}
        for method in rng.permutation(METHODS):
            net.load_state_dict(base)
            trial(net, str(method), old, new, y, ni, oi)
            scores[str(method)] = evaluate(net, *inputs)
        pair.append(scores)
        print(seed, side, flush=True)
        if side == 1:
            results.append(pair)
    (OUT / "vision.json").write_text(json.dumps(results, indent=1, allow_nan=False) + "\n")


def report():
    data = json.loads((OUT / "vision.json").read_text())
    fields = ["old_ce", "new_ce", "mean_ce", "old_accuracy", "new_accuracy", "mean_accuracy"]
    summary = {}
    with (OUT / "vision.csv").open("w") as f:
        write = csv.writer(f, lineterminator="\n")
        write.writerow(["method", "direction", *fields])
        for m in ["switch"] + METHODS:
            x = np.array([[r[m] for r in pair] for pair in data])
            a, b, c, d = x.transpose(2, 0, 1)
            y = np.stack([a, c, (a + c) / 2, b, d, (b + d) / 2], axis=2)
            summary[m] = y.mean(1)
            for name, matrix in zip(
                ["original-first", "permuted-first", "both"], [y[:, 0], y[:, 1], summary[m]]
            ):
                write.writerow([m, name, *matrix.mean(0)])
            print(m, summary[m].mean(0).round(5))
    weights = np.random.default_rng(731).multinomial(8, [1 / 8] * 8, 10000) / 8
    with (OUT / "vision-differences.csv").open("w") as f:
        write = csv.writer(f, lineterminator="\n")
        write.writerow(["a", "b", "metric", "mean", "lo", "hi"])
        for m in METHODS:
            if m == "two":
                continue
            delta = summary["two"] - summary[m]
            q = np.percentile(weights @ delta, [2.5, 97.5], axis=0)
            for name, mean, lo, hi in zip(fields, delta.mean(0), *q):
                write.writerow(["two", m, name, mean, lo, hi])


if __name__ == "__main__":
    if "--report" not in sys.argv:
        run()
    report()
