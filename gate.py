"""Ablate which coordinates receive tiny replay gradients. See GATE.md."""
import sys
import csv
import json
from vision import images, evaluate, gradient, torch, np, nn, F, direction_rule, OUT

SEEDS = range(7301, 7309)
ALPHA = .0005
METHODS = ['plain', 'fast', 'unseen', 'seen', 'all', '7.5%', '0.005%', '0.0005%', '0.00005%', '0.000005%']


def trial(net, method, old, new, labels, ni, oi):
    params = list(net.parameters())
    sizes = [p.numel() for p in params]
    m = torch.zeros(sum(sizes), device=new.device)
    v = torch.zeros_like(m)
    seen = torch.zeros_like(m, dtype=torch.bool)
    for t, (a, b) in enumerate(zip(oi, ni), 1):
        r = gradient(net, old[a], labels[a])
        g = gradient(net, new[b], labels[b])
        seen |= g != 0
        if method in ['all', 'unseen', 'seen']:
            ref = r if method == 'all' else r*(seen if method=='seen' else ~seen)
            h = torch.lerp(g, ref, ALPHA)
        elif method.endswith('%'):
            h = torch.lerp(g, r, float(method[:-1])/100)
        else:
            h = g
        m.lerp_(h, .1)
        v.mul_(.99).addcmul_(h, h, value=.01)
        d = (m/(1-.9**t))/((v/(1-.99**t)).sqrt()+1e-8)
        update = direction_rule(d, g, r, 'fast') if method == 'fast' else d
        if t == 1:
            base = (g*.1/(1-.9))/((torch.zeros_like(g).addcmul_(g,g,value=.01)/(1-.99)).sqrt()+1e-8)
            change = (update - base).square()
            stats = torch.stack([(~seen).float().mean(), ((~seen)*change).sum()/change.sum().clamp_min(1e-30)])
        with torch.no_grad():
            torch._foreach_mul_(params, 1-.0005*.01)
            torch._foreach_add_(params, [z.view_as(p) for p, z in zip(params, update.split(sizes))], alpha=-.0005)
    return stats.tolist()+[(~seen).float().mean().item()]


def run():
    torch.set_num_threads(4)
    torch.backends.cuda.matmul.allow_tf32 = False
    x, y = images(True)
    test, labels = images(False)
    results = []
    for seed in SEEDS:
        perm = torch.as_tensor(np.random.default_rng(seed).permutation(784), device=y.device)
        domains = x, x[:, perm]
        tests = test, test[:, perm]
        pair = []
        for side in range(2):
            rng = np.random.default_rng(2*seed+side)
            torch.manual_seed(seed)
            old, new = domains[side], domains[1-side]
            net = nn.Sequential(nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 256),
                                nn.ReLU(), nn.Linear(256, 10)).cuda()
            opt = torch.optim.AdamW(net.parameters(), lr=.001, betas=(.9, .99),
                                    weight_decay=.01, fused=True)
            for batch in torch.as_tensor(rng.integers(len(x), size=(640, 64)), device=y.device):
                opt.zero_grad(set_to_none=True)
                F.cross_entropy(net(old[batch]), y[batch]).backward()
                opt.step()
            base = {k:v.clone() for k, v in net.state_dict().items()}
            memory = rng.choice(len(y), 128, replace=False)
            oi = np.stack([rng.choice(memory, 64, replace=False) for _ in range(96)])
            oi = torch.as_tensor(oi, device=y.device)
            ni = torch.as_tensor(rng.integers(len(y), size=(96, 64)), device=y.device)
            scores = {}
            for method in rng.permutation(METHODS):
                net.load_state_dict(base)
                diagnostic = trial(net, str(method), old, new, y, ni, oi)
                scores[str(method)] = evaluate(net, tests[side], tests[1-side], labels) + diagnostic
            pair.append(scores)
            print(seed,side,flush=True)
        results.append(pair)
    (OUT/'gate.json').write_text(json.dumps(results, indent=1, allow_nan=False)+'\n')


def report():
    data = json.loads((OUT/'gate.json').read_text())
    fields = ['old_ce', 'new_ce', 'mean_ce', 'old_accuracy', 'new_accuracy',
              'first_unseen', 'first_fraction_sq_change_unseen', 'final_unseen']
    with (OUT/'gate.csv').open('w') as f:
        write = csv.writer(f, lineterminator='\n')
        write.writerow(['method', *fields])
        for m in METHODS:
            x = np.array([[r[m] for r in pair] for pair in data]).mean((0,1))
            row = np.insert(x[[0,2,1,3,4,5,6]], 2, (x[0]+x[2])/2)
            if m == 'plain':
                row[6] = np.nan  # Change relative to itself is undefined.
            write.writerow([m, *row])
            print(m, row.round(6))


if __name__ == '__main__':
    if '--report' not in sys.argv:
        run()
    report()
