# The worst midpoint path of the Chord algorithm

[Read the ten-page preprint](midpoint.pdf) · [TeX source](midpoint.tex) · [Scalar solver](solve.py) · [Numerical bounds](scaled.csv)

Imagine stretching a string between the endpoints of a concave polygonal graph. Split where the vertical gap from the string is greatest. Keep the side containing the original midpoint and repeat. How badly can the midpoint estimate miss after a given number of splits?

The [first paper](../chord/fixed-target.pdf) found a pattern by enumerating all paths through twelve splits. This follow-up gives a proof of the pattern at **every depth from four onward**. The proof combines exact finite certificates at depths 4–12 with an analytic argument for all larger depths.

## The result

In the hardest pattern the first two cuts discard tails from one end. Every remaining cut discards a tail from the other end. A reflection gives the same result. The second-hardest pattern switches after just one cut. These statements compare worst-case errors for entire patterns. They allow limiting cases where an individual input may only approach the bound.

| Splits | Hardest forward pattern, up to reflection | Worst remaining error relative to the initial midpoint gap |
|---:|:---|---:|
| 4 | LLHH | 3.81669% |
| 8 | LLHHHHHH | 0.16989% |
| 12 | LL followed by 10 H | 0.00895% |
| 16 | LL followed by 14 H | 0.000511% |
| 32 | LL followed by 30 H | 6.76 × 10⁻⁹% |

L discards a low-score tail and H discards a high-score tail. The derivation and code use **reverse order**, starting with the unresolved scores. This makes the hardest word H repeated k − 2 times followed by LL.

![The worst relative midpoint error multiplied by two to the number of splits converges to one quarter](scaled.png)

The second path's inverse relative error has a closed form, `(2 cos(π/(k+2)))^(k+2)`. The first path's value comes from one monotone scalar equation. The worst remaining fraction approaches 2⁻ᵏ/4 in relative terms. The figure rescales that fraction by 2ᵏ so that the limiting constant stays visible.

These are guarantees for a fixed rule in exact arithmetic. The [motivation from AI](../equal-slope.pdf) concerns a constrained linear prediction. End-to-end accuracy after real optimizer steps is a different question.

## Run it

From the repository root, run `make midpoint` with standard Python 3.12 and assertions enabled. The three commands behind this target are independent of third-party numerical packages.

```sh
python -S midpoint/finite.py
python -S midpoint/solve.py
python -S midpoint/replay.py
```

- [finite.py](finite.py) rechecks the first two patterns at each depth from four through twelve using the first paper's [rational witnesses](../chord/witnesses.json). [finite.csv](finite.csv) rounds lower bounds down and upper bounds up. The smaller inverse ratio is worse.
- [solve.py](solve.py) isolates the root of Equation 8 using scaled integers. It encloses the result of Equation 9, checks it against the earlier exhaustive bounds and writes [scaled.csv](scaled.csv) and [table.tex](table.tex). Depth 1,024 uses 1,023 recurrence steps per full evaluation. The number and size of integer operations grow with depth and requested precision.
- [replay.py](replay.py) constructs strict finite examples at 18 depths through 64 and runs the original mean splits forward with exact fractions. It also compares each proposed input with a lower certificate for the same path. This tests the construction independently of the large-depth case analysis.

For a single depth, use the solver from this directory.

```python
from solve import bounds
from fractions import Fraction

k = 32
(a, b), (c, d) = bounds(k)
print(float(Fraction(a, b)), float(Fraction(c, d)))
```

The returned pairs are exact rational endpoints for the **unscaled** remaining error. The floating-point display can make distinct endpoints look equal. Increase the optional `bits` argument for higher precision.

## Additional checks

With the [project dependencies](../requirements.txt), `make midpoint-challenge` reruns a separate search at depths 13 and 14. It enumerates 4,096 and 8,192 reverse words respectively after reflection. It uses SciPy to propose masses, then exact rational inequalities to decide whether a certificate passes. The two predicted words receive extra numerical refinement. Every other word must have a lower certificate above the second word's explicit example. [challenge.csv](challenge.csv) is a rounded display of the run. Its decimals are not used to verify inequalities. The proof at these depths is analytic and does not depend on the optional search.

`make midpoint-paper` rebuilds the checks, figure and PDF with Matplotlib, NumPy and a LaTeX installation including newtx and sourcesanspro. [The prior report](../chord/README.md) explains the original certificates.

## Status

AI-generated preprint, unreviewed. The Chord rule has a long history, including [Rote's sandwich analysis](https://doi.org/10.1007/BF02238642) and [Daskalakis, Diakonikolas and Yannakakis](https://arxiv.org/abs/1309.7084). Priority for these specific midpoint results is unverified. The proof has no formal proof-assistant check. Extending the classification to targets away from the midpoint remains open here.
