# Adaptive price queries for fractional selection

**Published 24 December 2026.** [Adaptive price queries for fractional selection](https://fuse.science/articles/FSE-2026-0012/) appeared in *FUSE Science Express* 1(1), 58–69, following automated editorial review. [Citation, verification scope and versions](publication/) · [Journal PDF](https://fuse.science/articles/FSE-2026-0012/fulltext.pdf) · [Supplement](https://fuse.science/articles/FSE-2026-0012/supplement.zip)

[Read the 24-page preprint dedicated to Julien](prices.pdf) · [Lean proofs](../formal/) · [Proof review guide](REVIEW.md) · [Source](prices.tex) · [Research notes](NOTES.md)

Suppose you can ask workers how much weight they hold above a score and what that weight is worth. You know the total weight and the mean. You want the highest-scoring 1% by weight and can split ties. What can you promise with only two questions?

Ask at the mean, then use the first answer to choose a price. You can guarantee **19% of the optimal extra value over giving everyone a 1% share**. In the stated model no deterministic two-query rule can promise more. The usual repeated mean split guarantees about 3.92%. The difference is in worst cases.

| Quota | Mean only | Mean + 1 price | Mean + 4 simultaneous prices | Mean + 8 simultaneous prices |
|---|---:|---:|---:|---:|
| 50% | 50% | 80.59% | 91.15% | 94.74% |
| 1% | 1% | 19% | 50.86% | 68.26% |
| One in a million | 0.0001% | 0.1999% | 8.29% | 24.95% |

Version 5 adds a [machine-checked lower bound](../formal/Prices/Random.lean) for every adaptive schedule, even with randomization. See the [exact certificates](CERTIFICATES.md) and [plain-text formulas](formulas.txt). The new [allocation example](application_check.py) measures why preserving a linear prediction can still change the realized decrease in a loss.

## What is a third question worth?

At a 1% quota the guarantee grows to **32.88%** if you send two prices together after asking at the mean. If you choose the third price after seeing the second answer, it grows to **55.19%**. The input list, quota and total number of questions stay the same.

| Quota | Mean then two together | Three sequential | Second price in normalized units |
|---|---:|---:|---:|
| 50% | 86.6025% | 94.9013% | 0.478982124246 |
| 25% | 79.7833% | 90.2487% | 0.319091611891 |
| 1% | 32.8804% | 55.1919% | 0.033335694053 |
| One in a million | 0.0159% | 6.2493% | 0.000256120847 |

Version 4 gives a recursion for every fixed deterministic schedule. [Table 2](prices.pdf#page=21) brackets each three-price fraction within 0.00000002 of its printed center using rational inequalities. [The checker](three.py) covers continuous ranges of possible observations. The general recursion is a mathematical characterization. Evaluating it efficiently for long schedules remains open.

The coordinator can get the same worst-case guarantee for a **number** with less information. At each price the oracle computes the quota times the centered price, plus the weighted sum of positive differences above that price. In each nonfinal round, send these values and one bit indicating whether the mass at or above the best price exceeds the quota. In the last round only the smallest value matters. An oracle that can compute these replies may still need to gather the underlying sums across workers. The result gives no hardware speedup or communication benchmark.

Here is a complete example using three individual queries. The coordinator never sees the tail mass. Run it from this directory.

```python
from fractions import Fraction as F
from three import compact_reply, estimate

rows = [(80, F(-19, 80)), (10, 0), (9, 1), (1, 10)]
def worker(price, need_bit):
    value, bit = compact_reply(rows, 1, 0, price)
    return value, bit if need_bit else None

certified = estimate(100, 0, 1, worker)
assert certified == F("5.51918535")  # optimal gain on this list is 10
```

The estimate uses a conservative lower bound on the minimax fraction. The full-reply implementation below also returns an allocation. The two outputs solve different parts of the task.

## What four rows can hide

Version 3 adds a direct proof of the two-price result. Three rows are always easy. Ask at the mean, then at the mean of whichever group contains the quota boundary. The second answer suffices to recover the exact value. With four rows, even a rule that knows the count faces the full worst case.

For example, give a worker either list below. The first query at zero returns weight 20 and sum 19. The prescribed second price is 1, and both lists return weight 10 and sum 19. The quota is one unit. The best possible payoff is 1.9 in the first list and 10 in the second.

| Weight | Score on list A | Score on list B |
|---:|---:|---:|
| 80 | −19/80 | −19/80 |
| 10 | 0 | 0 |
| 9 | 1.9 | 1 |
| 1 | 1.9 | 10 |

The common answer can certify at most 1.9, exactly 19% of 10. This example fixes one rule. The [Lean proof](../formal/) covers **every deterministic two-price rule**, including one that avoids the mean.

For exact recovery on n rows, n−1 rounds suffice. Section 6 proves that fewer rounds cannot give a positive uniform probability of exact recovery, even with any finite number of prices per round and the weights and ranking known. Scores can be arbitrarily close. The conclusion concerns their exact optimal value. It does not apply to returning only a ranking, fixed precision or a known score grid.

## When adaptation matters

Let α be the smaller of the selected and unselected fractions. After the mean, send m batches, with each batch informed by earlier answers. Multiply the batch sizes plus one to get D. For example, four sequential questions give D = 16. Sending all four at once gives D = 5.

For any fixed schedule, as α tends to zero the best deterministic guaranteed fraction divided by **(4ᵐ α)^(1/D)** tends to one. This limit can be inaccurate at finite quotas. Section 3 gives an exact finite method for one batch. Sections 4 and 5 give bounds for multiple batches and for randomized estimates.

The results count pairs of exact sums. They apply to finite weighted inputs of unknown size, with no score bounds or extra information. They say nothing directly about speed on a GPU, training accuracy, or algorithms with full array access.

## What to do when the uncertainty is small

Version 2 adds an exact range for the fraction of the remaining **additive gap** one more batch can leave. The gap is the difference between the best queried value of the dual and the best feasible value recovered from the replies. After 4 prices the optimal worst remaining fraction can range from about 7.95% to 20%, depending on the incoming information. These percentages describe the local uncertainty in the value, a different quantity from the table above.

An inexpensive choice works in every state. Take the interval where the lower model is at most the best queried value. Place 4 equally spaced prices strictly inside it, leaving 5 equal gaps. This guarantees at least a fivefold reduction in the uncertainty. Use `method="precision"` to try this rule. The paper also gives joint bounds on the number of batches needed to handle a small quota and a small relative error.

## A concrete example

Run from this directory with Python 3.12. The list is available only to the simulated worker and the independent check at the end. Each pair in the returned mixture gives a weight and a threshold or an explicit all/none rule.

```python
from fractions import Fraction as F
from batch import solve
from selection import opt, query, run

items = [(89, -2), (5, 3), (4, 10), (1, 15), (1, 108)]
worker = lambda price: query(items, price)
lo, hi, grid = solve(F(1, 100), 1)
result = run(100, 0, 1, worker, [], grid=grid[1:-1])
assert lo <= F(19, 100) <= hi
assert result.lower == F(163, 6)
assert result.lower <= opt(items, 1) <= result.upper
print(result.mix)
```

Here the arguments to `run` are total weight, uncentered total value, quota weight, oracle, and batch schedule. The optional normalized grid goes immediately after the mean. The solver includes both endpoints. Strip them before calling `run`.

This example deliberately shows a weakness. The worst-case grid for the quota only gets 27⅙ out of 108 on this list. The repeated mean split gets all 108. The first answer tells us the effective fraction is 1/11, since eleven units are at or above the mean. Replacing the grid by `solve(F(1, 11), 1)[2][1:-1]` also finds the optimum. The conditional analysis in Lemma 5 can exploit that information.

For adaptive batches, try `run(100, 0, 1, worker, [2, 1, 1])`. The default strategy uses the small-quota asymptotic policy with a precision fallback. Choose `method="uniform"` for geometric spacing with a precision fallback or `method="kelley"` for repeated mean splits of batch size one. The price proposals use dyadic root approximations. All replies, mixtures and returned bounds use rational arithmetic. The implementation favors auditability over throughput.

## Verification

From the repository root, run `make prices` with standard Python. It runs the following programs.

| Program | Check |
|---|---|
| [batch.py](batch.py) | Brackets all 20 computed entries of Table 1 with rational intervals and checks printed rounding |
| [check.py](check.py) | Reconstructs 2,511 pairs of lists and checks answers, sign-change cells, primal allocations, ties, reflections and adaptive schedules |
| [adversary.py](adversary.py) | Replays 700 adaptive transcript pairs, 20 common-chain instances and 256 different hidden intervals |
| [precision.py](precision.py) | Compares the exact contraction range against 1,920 direct interval sweeps with outward rounding |
| [replay_gap.py](replay_gap.py) | Builds 900 successive adversarial replies on finite lists and checks prior answers after each step |
| [exact_rounds.py](exact_rounds.py) | Tests 8,946 exact fills and 144 families of five distinct optima with identical histories |
| [three.py](three.py) | Brackets Table 2 with exact rational tests on 183,225 intervals |
| [check_three.py](check_three.py) | Verifies 2,880 reduced estimates, 24 pairs for Table 2 and two obstructions when the middle bit is hidden |
| [replay_information.py](replay_information.py) | Recovers 120 nested pairs of lists and checks 2,384 full replies through the changes of coordinates |
| [algebra.py](algebra.py) | Optional nonlinear inequalities using `z3-solver==5.5.0.0` or a compatible version, via `make prices-algebra` |

Run `make prices-paper` to also regenerate the illustration and build the manuscript with NumPy, Matplotlib and pdfLaTeX. The TeX installation needs newtx, Source Sans Pro and the packages in the preamble. The [PDF](prices.pdf) and its [figure](prices-figure.pdf) are included.

OpenAI Codex generated this research draft. No independent human proof review is claimed. Priority and correctness remain open to scrutiny.
