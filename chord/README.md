# Fixed-target error of the Chord algorithm

[Read the nine-page preprint](fixed-target.pdf) · [TeX source](fixed-target.tex) · [Midpoint bounds](bounds.csv) · [Other target fractions](quotas.csv)

Imagine a bent line and a ruler joining its endpoints. Mark the point where the line is farthest vertically from the ruler. Split there. Keep only the part containing the point you care about and repeat.

How much of the original vertical error at **your point** must disappear? At the midpoint, three splits guarantee exactly **1 − φ⁻⁵**, or about **90.983%**, with φ the golden ratio. At a target just 1% from the endpoint even four splits only guarantee about 22.794%.

![Certified gain by split count for four target fractions](quota-plot.png)

The input can be any finite concave polygonal graph. Its slopes and horizontal lengths can equivalently be thought of as scores and weights. Subtracting a line changes no vertical errors. The same result for convex graphs follows by negating the function.

## What's established and what's being proposed

[Chord has a long history](https://doi.org/10.1007/BF02238642). The area contraction is a consequence of [Daskalakis, Diakonikolas and Yannakakis, Lemma 3.11](https://arxiv.org/abs/1309.7084). The [probability quantization work of Bilgin et al.](https://arxiv.org/abs/2505.15283) also uses recursive mean splits.

The claims to scrutinize here are the reduction of a fixed-target worst case to reverse paths of length k, a constructive bound uniform in depth and target location, and the finite-depth constants. The paper and software were generated with OpenAI Codex. Priority is unverified. No independent review or proof assistant verification has taken place.

## Reproduce the certificates

From the repository root with a standard Python 3.12 installation, run `make certify`. The equivalent commands are below. No training, network access, numerical packages or GPU are needed.

```sh
python -S chord/verify.py
python -S chord/quotas.py
python -S chord/stress.py
python -S chord/crosscheck.py
python -S chord/tables.py
```

| Step | What it verifies |
|---|---|
| [verify.py](verify.py) | All 4,095 midpoint words through 12 splits, counting reflections once. Constructs a strict rational example per depth and separates its ratio from every competing path bound. |
| [quotas.py](quotas.py) | All 1,530 words for 20%, 5% and 1% targets through eight splits, keeping both orientations. |
| [stress.py](stress.py) | 1,694 weighted inputs with ties and variable quotas, plus 60 explicit constructions through 64 splits. |
| [crosscheck.py](crosscheck.py) | Recalculates all 5,625 objectives from edge scores and sums. Checks 2,349 partial derivatives by exact polynomial interpolation, including all through depth six and the lowest sampled ratio at every further depth. |
| [tables.py](tables.py) | Regenerates the two TeX tables from the rationally rounded CSV endpoints and checks their printed precision. |

[core.py](core.py) implements the reverse recurrence and the tangent certificate. Each JSON entry in [witnesses.json](witnesses.json) or [asymmetric.json](asymmetric.json) is a list of positive rational variables for one reverse word. H adds an upper tail and L a lower tail. The order of variables is high group first, then low. Each nonempty group lists its terminal mass and every addition except the last, whose mass follows from the budget. A missing group has its entire budget at the start. For asymmetric data the outer key n means high budget 1 and low budget n − 1.

For a second calculation of derivatives, scale the i-th variable by 1 + t. Each term of the recurrence divides by that variable at most once and has numerator degree at most k in it. Multiplying the result by 1 + t gives a polynomial of degree at most k + 1. Its derivative at zero follows from forward differences at integer arguments. Values outside the feasible mass domain are only algebraic evaluations of this polynomial.

## Rebuild or search

`make preprint` includes the checks, redraws the figures and builds the PDF. It uses NumPy, Matplotlib and a LaTeX installation with newtx and sourcesanspro. The versioned PDF includes the two tables generated from the certificates.

To regenerate numerical witness proposals, run the following in a disposable checkout with the [numerical dependencies](../requirements.txt). These commands overwrite witness files. SciPy search can vary between environments, and the verifier can reject a weak proposal. This search is unnecessary for checking the published bounds.

```sh
export OPENBLAS_NUM_THREADS=1
python chord/find.py 12
python chord/refine.py
python chord/quotas.py --propose
make certify
```

## Original open problem

At the midpoint, after reflection, every certified worst reverse word from depth 4 through 12 consists of k − 2 high additions followed by two low additions. Can one prove this for every larger k, or exhibit a word with a smaller ratio? The current certificate count doubles with each additional depth. A structural argument would be more useful than a bigger machine.

**Follow-up.** The [midpoint preprint](../midpoint/midpoint.pdf) gives a proof of this pattern for all depths from four onward and a scalar method to compute the exact bound. The [asymmetric follow-up](../asymmetric/) gives a reduction to at most one switch for any interior target.
