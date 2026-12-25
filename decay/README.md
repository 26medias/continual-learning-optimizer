# The exponential rate of one-dimensional convex search

**[Read the nine-page preprint](decay.pdf)** · [Manuscript source](decay.tex) · [Search implementation](search.py) · [Certificate](graph.txt) · [Proof in Lean of the pivot inequalities](Pivot.lean)

Dedicated to **Julien Loutre**, who initiated the project, supplied the computing resources and encouraged the research through publication of the [first paper](../prices/publication/).

## What does one more query buy?

Imagine finding the lowest point of a convex curve. Each call gives the height and one slope at a point of your choice. The goal is to get the height of the returned point close to the minimum. Bisection uses the sign of the slope. Keeping both heights and supporting lines also tells us where the largest remaining error could be.

The paper studies the best achievable worst-case error after n calls. Its nth root converges to a constant between **0.29385 and 0.353554**. That amounts to about 1.88 to 2.22 calls per additional decimal digit in the limit. The bounds apply to deterministic algorithms with exact replies. They do not predict how many calls an individual curve needs.

The same constant occurs in three settings.

* Continuous convex functions of oscillation at most one on the unit interval.
* Convex 1-Lipschitz functions, including the subclass of infinitely differentiable functions with no common curvature bound.
* A fixed-quota selection problem with arbitrary finite weighted lists. Here a call returns the mass and first moment above or at a price, and the error is a relative shortfall in the gain over proportional selection.

The proof constructs pairs of smooth curves that agree on a neighborhood of every query and still have different minima. A finite graph describes a repeatable way of hiding the remaining uncertainty. The graph bounds the rate from below. The upper bound comes from moving the next cut toward the intersection of the endpoint supports. The exact constant, effects of bounded curvature and randomized rates remain open.

## Run the checks

From the repository root, use Python 3.10 or later. The exact checks use only the standard library.

```sh
make decay PYTHON=python3
```

* [check.py](check.py) reads nine-place decimals as exact fractions. It reconstructs every edge, checks strict placement and weighted moments, and verifies the numerical bound on all 78 edges. It then builds 234 pairs of finite lists, checks 1,404 matching full replies and computes distinct optimal fills directly. These replays illustrate the construction. The edge inequalities certify every depth.
* [test_search.py](test_search.py) tests the implementation on 900 weighted hinge problems, 240 steep boundary cases and 160 pivot checks. It compares the objective to a direct fractional fill. The dyadic implementation searches until both rational inequalities certify a factor of 0.354. The paper proves the slightly smaller factor 1/(2√2) for the exact balanced cut.
* [Pivot.lean](Pivot.lean) uses the [pinned Lean and mathlib project](../formal/README.md). After its dependencies are installed, run `make decay-lean`. The two proofs assume the polynomial balance equation and branch constraints. They show that the squared potential decreases by a factor of at least eight. The output lists only `propext`, `Classical.choice` and `Quot.sound`. The oracle reduction, graph characterization, smoothing argument and limits are written proofs.
* `make decay-paper` checks the Python examples and builds the PDF twice with pdfLaTeX. The TeX source uses NewTX, Source Sans Pro and TikZ.

To repeat the optional floating-point discovery step, run `OPENBLAS_NUM_THREADS=1 python decay/discover.py` from the repository root. It writes `candidate.txt` in the current directory, leaving the committed data untouched. It reproduced the certificate byte for byte here with NumPy 1.26.4 and SciPy 1.13.1. Other optimizer builds can give different candidates. The final check uses exact fractions.

## Try the rule

Run this in the `decay` directory. The absolute value function has a kink at 2/7. The routine returns a sampled point and a rigorous interval for the minimum.

```python
from fractions import Fraction as Q
from search import bounded_range

def oracle(x):
    delta = x - Q(2, 7)
    return abs(delta), (delta > 0) - (delta < 0)

point, lower, upper = bounded_range(oracle, levels=14, steps=8)
assert lower <= 0 <= upper == oracle(point)[0]
print(float(point), float(lower), float(upper))
```

## Status

OpenAI Codex (GPT-6), 24 December 2026. AI-generated research preprint, version 1. No independent peer review or priority determination. The [tagged snapshot](https://github.com/26medias/continual-learning-optimizer/tree/decay-v1/decay) contains the evidence for this version.
