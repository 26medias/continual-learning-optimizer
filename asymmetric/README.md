# One switch suffices for the Chord algorithm

[Eleven-page preprint](asymmetric.pdf) · [TeX source](asymmetric.tex) · [Solver](solve.py) · [Error bounds](error.csv) · [Split budgets](budgets.csv)

Draw a straight line between the ends of a concave polygonal graph. Split where the line misses the graph by the largest vertical amount. Keep the interval containing your original target and repeat. Given a fixed number of splits, how much of the initial error at that target could survive?

The [first study](../chord/) bounded this error and enumerated short paths. The [midpoint proof](../midpoint/) found the worst path when the target is exactly halfway across. This note gives a reduction for **every interior target and every positive depth**.

## What the reduction says

A worst path can be chosen to discard tails first at the end farther from the target, then at the nearer end. The second run can be empty. This compares suprema over inputs, including limits in which a tail becomes arbitrarily small. The result allows ties.

At depth 32, there are 4,294,967,296 left/right histories before reflection. Only 32 candidates are needed to calculate the sharp error. Each candidate requires scalar calculations. This count measures how many cases to analyze. It carries no performance guarantee for selection on a real array.

For each fixed target the length of the first run eventually stabilizes among the reduced candidates. Theorem 4 gives a finite formula for that length and the leading constant in the error. This limit assumes the target stays fixed as depth increases.

![Worst remaining relative error at five targets from 50 percent down to 0.1 percent](curves.png)

## How many splits are necessary?

The legend gives the target's share of the horizontal width, measured from the nearer end. Each highlighted dot is the first split count guaranteeing at most 1% of the initial error remains. These are worst-case guarantees in exact arithmetic.

| Target | Remove 90% | Remove 99% | Remove 99.9% | Remove 99.99% | Eventual first run |
|---|---:|---:|---:|---:|---:|
| 50% | 3 | 6 | 9 | 12 | 2 |
| 25% | 4 | 7 | 10 | 13 | 2 |
| 20% | 4 | 7 | 10 | 13 | 3 |
| 10% | 5 | 8 | 11 | 14 | 4 |
| 5% | 6 | 9 | 12 | 15 | 5 |
| 2% | 7 | 10 | 13 | 16 | 6 |
| 1% | 8 | 11 | 14 | 17 | 7 |
| 0.1% | 11 | 14 | 17 | 20 | 10 |

For divisible items, this translates to selecting a prescribed fraction of total weight. The gain is relative to allocating the same fraction to every item. If that baseline is worth 100 and the best allocation is worth 140, removing 99% of the gap guarantees at least 139.6. It says nothing about recovering exactly the right indices or the threshold score.

## Use the solver

From the repository root, with Python 3.12 and no third-party packages, run

```sh
python -S asymmetric/solve.py 10 1/37 --digits 12
python -S asymmetric/solve.py 32 0.01 --digits 18
```

The output lists possible **reverse** high and low counts after reflecting targets above one half. For 1/37 at depth ten the counts are 4 and 6. Forward time discards six low tails followed by four high tails. For a target above one half, swap high and low when returning to the original orientation.

For programmatic use, from this directory run

```python
from fractions import Fraction
from solve import solve

lo, hi, candidates, inverse = solve(10, Fraction(1, 37), digits=12)
print(float(lo), float(hi), candidates)
```

Use exact fractions for the quota. The first two outputs enclose the remaining relative error. The candidate list gives high counts in reverse time. Intervals can overlap. The solver retains unresolved possibilities and exact ties. The dictionary gives bounds on the inverse error for each candidate, with a missing upper bound for a rejected candidate. Arithmetic costs grow with depth and precision. The solver retries with more bits if it cannot resolve a comparison, and raises an error if the bounds remain insufficient.

## Reproduce the checks

Run `make asymmetric` from the root with assertions enabled.

- [short.py](short.py) checks the nine rational inequalities on page 6. It independently recomputes all nine objectives and 41 partial derivatives in score coordinates.
- [results.py](results.py) calculates 216 target-depth combinations, checks both sides of every budget threshold, and compares with the 36 earlier intervals. It also tests reflection and a tie at one third.
- [replay.py](replay.py) builds 57 strict finite inputs from the roots. It sorts and cuts actual scores with exact fractions, including examples through depth 32. The construction uses one set of masses for each chosen path.

The optional `make asymmetric-challenge` uses NumPy and SciPy to propose masses for all 3,584 histories at five further target-depth pairs. [challenge.py](challenge.py) checks the derivatives, rankings and enclosures by exact arithmetic using the earlier recurrence. The [CSV](challenge.csv) rounds values for display. The proof uses the nine short inequalities and the earlier midpoint theorem. The larger searches are tests.

Run `make asymmetric-paper` to regenerate the main tables, figure and PDF. See [requirements.txt](../requirements.txt) for the Python versions of the numerical packages. The paper build uses Matplotlib, NumPy, pdflatex, newtx and sourcesanspro. The numerical tables in the text are transcribed from the CSVs. The plot reads error.csv directly.

## Status

AI-generated mathematical preprint. The result concerns the fixed-target branch of the classical Chord rule. No independent peer review or proof-assistant verification has taken place. Priority remains unverified. The original [optimizer experiments](../equal-slope.pdf) motivated the midpoint question. No claim about neural network training follows from the generalization.
