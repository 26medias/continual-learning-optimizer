# Two price queries in Lean 4

This project checks a claim from [Adaptive price queries for fractional selection](../prices/prices.pdf). Give a coordinator the total weight, mean, and a quota of 1% by weight. Each of two queries reports the weight and total value at or above a price. The best possible guaranteed fraction of the **extra** value over uniform allocation is exactly **19%**. Even four rows suffice to force this limit.

The proof treats every smaller quota fraction α in (0, 1/2]. It covers the two-price formula of Theorem 2 and the known-count statement of Theorem 10. The exact-recovery round bound in Theorem 9, larger batches, asymptotics, randomization, numerical implementations and priority are outside the proof.

## Check it

Install [Lean using elan](https://lean-lang.org/install/) with Git and a POSIX shell. Run these commands from the repository root. The first run needs network access for the pinned toolchain, dependencies and mathlib build cache.

    cd formal
    sh check.sh

The script fetches the necessary mathlib modules, builds the project with warnings treated as errors and inspects the theorem dependencies. It expects only the standard Lean axioms `propext`, `Classical.choice` and `Quot.sound`. The toolchain and mathlib are both v4.19.0. The [manifest](lake-manifest.json) pins the transitive dependencies. For a repeat run with dependencies installed, use the following.

    lake build
    lake env lean Prices.lean

## What to audit

Read the definitions and theorems before the proof scripts. A verified theorem can still model the wrong problem.

1. [Model](Prices/Model.lean) starts with a finite list of positive real weights and real scores. The scores have known weighted mean zero. Subtracting the known mean from each raw score shifts prices by that mean and subtracts mean times mass from every reply. At fixed quota the centered objective is precisely the gain over proportional allocation. The predicate `fill` allows each individual weight to be split independently.
2. [Upper](Prices/Upper.lean) defines the rule `two`. The first price is zero. With first reply (M,P) and quota A, the second price is tP/A if M ≥ A and −tP/(W−A) otherwise. The latter case uses the complement of the queried set, keeping the original tie convention. The scalar output is nonnegative, attained by a feasible fill and at least the claimed fraction of *every* feasible payoff. An explicit allocation can be obtained by mixing the two indicated sets. The Lean conclusion asserts existence of that fill.
3. [Count](Prices/Count.lean) shows that splitting a row into two half-weight rows preserves all replies and possible payoffs. [Lower](Prices/Lower.lean) uses pairs of lists with at most four rows. The first price is an arbitrary real, the second an arbitrary function of the first reply and the output an arbitrary function of both replies. The negative result applies even if the output is only a lower estimate bounded by a feasible payoff. It applies for every fixed row count n ≥ 4. The individual weights are hidden.
4. [Exact](Prices/Exact.lean) states the result as two inequalities in `Optimal`. For any W > 0 the proposed rule works for every A with min(A,W−A) ≥ αW. A larger guarantee fails already at W = 1/α and A = 1. The quantifiers permit a different rule for every known W, A and n. The conjunction identifies the minimax constant without defining a supremum.

## Main results

| Lean declaration | Statement |
|---|---|
| Prices.twoPricesSmall | If 0 < α ≤ 1/4, the answer is 2√α − α with t = √α/(2 − √α). |
| Prices.twoPricesLarge | If 1/4 ≤ α ≤ 1/2, there is a unique t in (0,1) solving (1−t)² = (1−α)t(1+t)². The answer is 4t/(1+t)². |
| Prices.onePercent | With α = 1/100, t = 1/19 and the guarantee is 19/100. |
| Prices.Optimal.unrestricted | The obstruction for known row counts also applies to unrestricted lists. |

[Prices.lean](Prices.lean) prints the definitions, statements and axiom dependencies. OpenAI Codex produced this formalization and the paper. The kernel checks the formal implications. Human assessment of significance and the correspondence with the intended problem remains open.
