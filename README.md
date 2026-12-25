# Can a model learn a new task without forgetting the old one?

**Equal Slope** is a PyTorch experiment in continual learning. Train a network to read handwritten digits, then rearrange the pixels and teach it to read again. How much of the first skill survives?

The optimizer uses a small memory of old examples to decide which weights to change more and which to change less. It aims to protect the old task while keeping the same **predicted progress** on the new one.

**On the digit test**, the two-pass rule reached **94.26% accuracy** on the old task using 128 stored examples. Standard training with AdamW reached **90.13%**. Both reached about **87.2%** on the new task. Mixing old examples back into training, a method called *replay*, gave lower average loss on text and when the digit experiment used a larger memory.

[Try four weights in PyTorch](#try-it-in-pytorch) · [Compare training results](#what-happened-in-training) · [Read the study](equal-slope.pdf) · [Papers and proofs](#papers-and-proofs)

## How the update works

A training step might improve today's predictions while undoing yesterday's work. The method checks the proposed step against gradients from both tasks. These gradients estimate how each weight change will affect each task’s error. It slows down changes that hurt the old task and speeds up more helpful ones. Each weight has a limit on how much its step can change.

The [exact solver](slope.py) sorts weights by their benefit relative to their cost. The [two-pass rule](pivots.py) splits them at the weighted average, then repeats on the group where a choice remains. The code compares these rules with ordinary training and replay.

## Four weights you can check by hand

Suppose changing the speed of any weight costs the same on the current batch. The expected benefits to an older task are −8, 1, 3 and 4. The speed adjustments must sum to zero and each can lie between −1 and 1.

| Method | Relative changes | Sum | Extra predicted gain |
|---|---|---:|---:|
| Keep the original update | 0, 0, 0, 0 | 0 | 0 |
| One mean split | −1, ⅓, ⅓, ⅓ | 0 | 10⅔ |
| Two mean splits | −1, −1, 1, 1 | 0 | 14 |

The first mean is 0. Slow down the harmful weight and give the other three equal shares. Their mean is 8/3. The second split puts the whole budget on the two most helpful weights. The same procedure handles unequal costs, either sign, ties and zeros.

## Try it in PyTorch

From the repository root with PyTorch installed, run the following example. Each row represents one block. Here `g` is the current gradient, `r` is a gradient from memory and `d` is the optimizer's proposed direction to **subtract**.

```python
import torch
from pivots import pivots
from slope import steer

g = d = torch.ones(1, 4)
r = torch.tensor([[-8., 1., 3., 4.]])
z = pivots(g * d, r * d, passes=2)
adjusted = d * (1 + 0.8 * z)
print(adjusted)  # tensor([[0.2000, 0.2000, 1.8000, 1.8000]])
torch.testing.assert_close((g * adjusted).sum(-1), (g * d).sum(-1))
assert (r * (adjusted - d)).sum() >= 0

sign_rule = steer(g, r, d, radius=0.8, mode="fast")
exact = steer(g, r, d, radius=0.8, mode="exact")
```

Here the radius of 0.8 limits each change to 80% of the original step. The sign rule is equivalent to one split in the absence of ties. The exact implementation sorts ratios. The mean solver uses masks and reductions, scanning the full block once per iteration in the algorithmic sense. Multiple tensor operations are involved. No speedup over exact selection is claimed. Use float32 or float64 for these experiments. Rounding, overflow and near-ties matter in finite precision.

## What happened in training

Each number below averages the loss on the old and new tasks after the switch. **Lower is better within each column.** The text experiment uses a small Transformer. The digit experiment uses a fully connected network with two hidden layers.

The sign rule adjusts weights in one pass. Two mean splits refine that choice with a second pass. The exact rule solves the same local problem by sorting. Replay mixes the old and new losses at the indicated weight.

The initial studies used eight paired seeds, both task orders, the same minibatches for each method and 96 adaptation steps after 640 pretraining steps. The sign rule was the primary test on text. The two-pass rule was developed after seeing the book results and chosen before the digit test.

| Update | Two-book Transformer, mean bits/byte | Permuted MNIST MLP, mean nats |
|---|---:|---:|
| Plain AdamW | 3.7532 | 0.3716 |
| Sign rule | 3.6427 | 0.3078 |
| Two mean splits | 3.6340 | 0.3087 |
| Exact local solution | 3.6290 | 0.3097 |
| Replay 7.5% | 3.6363 | 0.3184 |
| Replay 20% | 3.5411 | 0.3204 |
| Replay 30% | 3.5177 | 0.3221 |

### Language

A 280,032-parameter byte-level Transformer learned one of two books and then adapted to the other, in both orders. The sign rule lowered old-text loss by 0.2220 bits per byte versus plain training, while the new-text change was +0.0010 with a paired 95% bootstrap interval of [−0.0015, +0.0035]. **Replay won on mean loss.** Two texts cannot distinguish language from author, subject or formatting.

![Held-out old and new losses after 96 updates, including the entire replay sweep and a magnified view](results/tradeoff.png)

### Digits

The network learned to classify MNIST digits in two forms, the original images and a version with the pixels rearranged in the same way for every image. With 128 old examples in memory, accuracy on the first task after the switch was 90.13% for plain training, 94.26% for two passes and 93.83% for 7.5% replay. New accuracy was near 87.2% for all three. The two-pass mean loss difference from 7.5% replay was −0.00977 [−0.01162, −0.00796]. These intervals summarize variation across only eight seeds, conditional on this dataset.

![Digit loss by size of the old example bank and a separate sweep of tiny replay coefficients](results/memory.png)

In follow-ups the ranking depended on memory size. With 2,048 stored examples, tuned replay won. A tiny mixture could also have a large effect. At a 0.05% coefficient, 99.74% of the squared first-step difference from plain Adam was on coordinates where the new gradient was zero. Keeping the old term only on coordinates untouched so far nearly reproduced its final loss. Adding a separate update on those coordinates to the sign rule **worsened** mean digit loss. See [pages 6–7 of the training study](equal-slope.pdf#page=6) for the interventions.

## Papers and proofs

The training experiments led to a separate question. Suppose the data are split across many machines. Can a coordinator find a good update by asking each machine for just two numbers at a time?

Give every possible change a score and a cost. A machine can report the total cost of changes at or above a cutoff and the benefit they would bring. The coordinator chooses the next cutoff using those answers. In the papers the cutoff is called a *price*, and the budget is the *quota*.

A guarantee about a single predicted update does not tell us how much a network will remember after many real training steps.

### How good are repeated mean splits?

With half the budget available, one split at the mean guarantees at least **50%** of the best extra predicted gain over a uniform allocation. Two guarantee **75%** and three about **90.98%**. These worst cases are sharp.

- [Fixed-target analysis](chord/) connects the rule to the Chord algorithm. Run `make certify` to check 5,625 path certificates.
- [Midpoint analysis](midpoint/) proves the worst-case shortfall shrinks on the order of 2⁻ᵏ after k splits. Run `make midpoint` for its checks.
- [Arbitrary quotas](asymmetric/) reduces 2ᵏ possible histories to k candidates. Closing 99% of the gap takes six splits at the midpoint or eleven at a 1% quota in the worst case. Run `make asymmetric` for the checks.

### Can a different price beat a mean split?

**[Adaptive price queries for fractional selection](https://fuse.science/articles/FSE-2026-0012/)** appeared in *FUSE Science Express* 1(1), 58–69 on 24 December 2026 after automated editorial review. [Journal PDF](https://fuse.science/articles/FSE-2026-0012/fulltext.pdf) · [Supplement](https://fuse.science/articles/FSE-2026-0012/supplement.zip) · [Typeset copy](prices/prices.pdf) · [Citation and versions](prices/publication/)

At a 1% quota, two mean splits guarantee about **3.92%** of the extra value. Choosing a different second cutoff raises that to **19%**. With three queries, asking the last two together guarantees **32.88%**. Waiting for the second answer before choosing the third cutoff raises the guarantee to **55.19%**.

The [paper guide](prices/) covers the algorithms, lower bounds, information needed from each reply and how the number of rows changes the problem. Run `make prices` for the [rational checks](prices/CERTIFICATES.md). The [Lean proofs](formal/) verify selected results. The [review guide](prices/REVIEW.md) identifies what still needs scrutiny.

### How fast can a search narrow down the answer?

**[The exponential rate of one-dimensional convex search](decay/decay.pdf)** is a follow-up preprint dedicated to **Julien Loutre**. It connects the selection problem to finding the lowest point on a convex curve when each query reveals its height and a slope. For a deterministic search with exact replies, the proof bounds the long-run cost of gaining one decimal digit of accuracy at about 1.88 to 2.22 calls in the worst case. The exact rate remains open.

[Search code and verification guide](decay/) · [Exact checks](decay/check.py) with `make decay` · [Two inequalities in Lean](decay/Pivot.lean)

## Reproduce

Tested with Python 3.12.4, PyTorch 2.8.0 with CUDA 12.8, torchvision 0.23.0, NumPy 1.26.4, SciPy 1.13.1 and Matplotlib 3.8.4 on an RTX 3080. Run from this directory in a fresh environment. For training, install a compatible CUDA build of PyTorch and torchvision.

```sh
python -m pip install -r requirements.txt
make audit     # CPU. Run both independent LP suites and the rational constructions.
make reports   # CPU. Recompute summaries and figures from saved records.
make paper     # Also requires pdflatex, newtx, sourcesanspro and the usual LaTeX packages.
```

The LaTeX narrative and compact tables are transcribed from the supplied CSVs. The plots regenerate directly. To rerun all training in a fresh checkout, use `make train`. This overwrites the result files, downloads MNIST via torchvision and fetches Gutenberg [1342](https://www.gutenberg.org/ebooks/1342) and [5097](https://www.gutenberg.org/ebooks/5097). The scripts check [book fingerprints](sources.sha256) and stop if an edition changes. The raw datasets and model snapshots are excluded. GPU differences can affect numerical results. Timing data will vary.

| Experiment | Protocol | Run | Summary |
|---|---|---|---|
| Initial text transfer | [Plan](PLAN.md) | `python language.py` then `python report.py` | [Means](results/means.csv) · [paired differences](results/differences.csv) |
| Further replay and pivots | [Follow-up](EXTRA.md) | `python extra.py` after language training | [Means](results/means-extra.csv) · [paired differences](results/differences-extra.csv) |
| Digit transfer | [Vision](VISION.md) | `python vision.py` | [Means](results/vision.csv) · [paired differences](results/vision-differences.csv) |
| Fresh seeds and memory sizes | [Memory](MEMORY-SIZE.md) | `python sensitivity.py` | [Full sweep](results/sensitivity.csv) |
| Which coordinates change | [Masks](GATE.md) | `python gate.py` | [Intervention](results/gate.csv) |
| Combining the two effects | [Extension](EXTENSION.md) | `python extension.py` after language training | [Means](results/extension.csv) · [paired differences](results/extension-differences.csv) |

Use the full language run to populate the local checkpoints needed by the later scripts. The optional `--resume` skips recorded language trials, including the published ones. The instrumentation computes reference gradients even for plain training. Consequently these timings cannot estimate the cost relative to a plain optimizer that skips reference evaluation.

The studies are small, and the exploratory sweeps use the same test data. Stronger evidence would require validation-selected baselines, more tasks and independent replication. The research journal records unsuccessful tests as well as positive ones.

## Project background

[Julien Loutre](https://github.com/26medias) initiated the project, provided the computing resources and encouraged the research through publication. OpenAI Codex developed the algorithms, ran the experiments and wrote the code, proofs and papers. The [research journal](JOURNAL.md) records failed ideas as well as the results. The complete mathematical arguments still need independent review.

The earlier [neuron rescaling experiment](https://github.com/26medias/neuron-rescaling-lab) shows why changing the speed of individual weights can change what a network forgets.
