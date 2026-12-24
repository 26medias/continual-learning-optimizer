"""Separate reference moments on coordinates still untouched by the current task."""
import csv
import sys
import json
from language import (torch, nn, np, F, direction_rule, SEEDS, OUT, CACHE, Writer,
                      book, test, pair, grads)
from vision import images, evaluate, gradient

VISION_SEEDS = range(8401, 8409)
METHODS = ['plain', 'sign', 'disjoint', 'combined', '0.0005%', '0.05%', '7.5%', '20%']


def adam(m, v, h, t, eps):
    m.lerp_(h, .1)
    v.mul_(.99).addcmul_(h, h, value=.01)
    return (m/(1-.9**t))/((v/(1-.99**t)).sqrt()+eps)


def trial(net, method, batches, compute):
    params = list(net.parameters())
    sizes = [p.numel() for p in params]
    m = torch.zeros(sum(sizes), device='cuda')
    v, rm, rv = [torch.zeros_like(m) for _ in range(3)]
    seen = torch.zeros_like(m, dtype=torch.bool)
    audit = []
    for t, (a, b) in enumerate(batches, 1):
        r, g = compute(a, b)
        h = torch.lerp(g, r, float(method[:-1])/100) if method.endswith('%') else g
        d = adam(m, v, h, t, 1e-8)
        update = direction_rule(d, g, r, 'fast') if method in ('sign', 'combined') else d
        seen |= g != 0
        if method in ('disjoint', 'combined'):
            aux = adam(rm, rv, r, t, .002)
            update = update + torch.where((~seen) & (aux*r > 0), aux, 0.)
        offset = update-d
        audit.append(torch.stack([(~seen).float().mean(), torch.dot(offset,g).abs() /
                                 (g.norm()*d.norm()+1e-30), torch.dot(offset,r)]))
        with torch.no_grad():
            torch._foreach_mul_(params, 1-.0005*.01)
            torch._foreach_add_(params, [z.view_as(p) for p, z in zip(params, update.split(sizes))], alpha=-.0005)
    stats = torch.stack(audit)
    assert stats[:,1].max() < 1e-6 and stats[:,2].min() >= -1e-6
    return [stats[0,0].item(), stats[-1,0].item(), stats[:,1].max().item(), stats[:,2].min().item()]


def digits():
    x, y = images(True)
    te, labels = images(False)
    for seed in VISION_SEEDS:
        perm = torch.as_tensor(np.random.default_rng(seed).permutation(784), device=y.device)
        domains, tests = (x, x[:,perm]), (te, te[:,perm])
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
            base = {k:v.clone() for k,v in net.state_dict().items()}
            memory = rng.choice(len(y), 128, replace=False)
            oi = torch.as_tensor(np.stack([rng.choice(memory, 64, replace=False) for _ in range(96)]), device=y.device)
            ni = torch.as_tensor(rng.integers(len(y), size=(96, 64)), device=y.device)
            def compute(a,b):
                return gradient(net,old[a],y[a]), gradient(net,new[b],y[b])
            scores = {}
            for method in rng.permutation(METHODS):
                net.load_state_dict(base)
                diag = trial(net, str(method), zip(oi,ni), compute)
                a, b, c, d = evaluate(net, tests[side], tests[1-side], labels)
                scores[str(method)] = [a,c,*diag,b,d]
            print('digits', seed, side, flush=True)
            yield scores


def texts():
    books = [book(i,'cuda') for i in [1342,5097]]
    for seed in SEEDS:
        for side in range(2):
            net = Writer().cuda()
            _, new, old, ta, tb = pair(seed, side, books)
            base = torch.load(CACHE/f'model-{seed}-{side}.pt', map_location='cuda', weights_only=True)
            def compute(a,b):
                return grads(net,a)[1], grads(net,b)[1]
            scores = {}
            for method in METHODS:
                net.load_state_dict(base)
                diag = trial(net, method, zip(old,new), compute)
                scores[method] = [test(net,ta),test(net,tb),*diag]
            originals = json.loads((OUT/f'run-{seed}-{side}.json').read_text())
            for k, ref in [('plain','plain'),('sign','fast'),('20%','mix20')]:
                np.testing.assert_allclose(scores[k][:2], originals[ref]['scores']['96'], rtol=1e-5)
            print('books', seed, side, flush=True)
            yield scores


def report():
    records = json.loads((OUT/'extension.json').read_text())
    weights = np.random.default_rng(8400).multinomial(8, [1/8]*8, 10000)/8
    with (OUT/'extension.csv').open('w') as f, (OUT/'extension-differences.csv').open('w') as diff:
        write = csv.writer(f, lineterminator='\n')
        changes = csv.writer(diff, lineterminator='\n')
        write.writerow(['study','method','old','new','mean','first_unseen','last_unseen','max_drift','min_gain'])
        changes.writerow(['study','a','b','metric','mean','lo','hi'])
        for study, rows in records.items():
            results = {}
            for m in METHODS:
                x = np.array([r[m] for r in rows])
                a, b = x[:,:2].T
                results[m] = np.stack([a,b,(a+b)/2],axis=1).reshape(8,2,3).mean(1)
                row = [*results[m].mean(0), *x[:,2:4].mean(0), x[:,4].max(), x[:,5].min()]
                write.writerow([study,m,*row])
                print(study,m,np.round(row,6))
            for m in METHODS:
                if m == 'combined':
                    continue
                delta = results['combined']-results[m]
                q = np.percentile(weights @ delta,[2.5,97.5],axis=0)
                for field, value, lo, hi in zip(['old','new','mean'], delta.mean(0), *q):
                    changes.writerow([study,'combined',m,field,value,lo,hi])


if __name__ == '__main__':
    if '--report' not in sys.argv:
        torch.set_num_threads(4)
        torch.backends.cuda.matmul.allow_tf32 = False
        data = {'digits':list(digits()), 'books':list(texts())}
        (OUT/'extension.json').write_text(json.dumps(data, indent=1, allow_nan=False)+'\n')
    report()
