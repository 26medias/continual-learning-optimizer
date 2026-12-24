# How to challenge the results

This is a reading guide for independent review. The author of the draft is an AI system. No independent review is claimed.

## What would refute the main theorem?

1. Construct a legitimate strategy that beats the stated worst case while learning only the specified sums, total weight and mean. A method that also queries extrema or receives individual items belongs to a richer model.
2. Find an adaptive transcript in Section 4 for which the final polygon changes an earlier left derivative. A change in a derivative matters even if the reported dual value is preserved, because the oracle also reports mass.
3. Find a sequence of instances with a fixed schedule and vanishing quota that violates the leading constant. A growing number of batches would test a different statement.
4. For randomization, find a price that distinguishes multiple unresolved indices outside the exceptional intervals, or a price that reveals an unbounded expected number of hidden bits in a single round of fixed capacity.

## Short route through the proof

- Start with the three-score and four-score lists in the introduction. Check every mass and sum by hand. Lemma 4 generalizes the ambiguity by adding a horizontal floor below the observed values. The maximum of the observed supports must give a legitimate input with exactly the original total and mean.
- In Lemma 5 minimize over both candidate right heights. For a proposed negative left contact of height P, the options H = t and H = P can exchange order. Try s = 0, t = 1, a slope change exactly at zero and a positive slope approaching the exterior slope. These cases expose errors in simpler formulas.
- In Section 4.1 check how the first positive response differs from an interior pair. Verify that the analysis of the last negative response uses the value at the previous contact. The factor four enters in that step.
- In Section 4.2 the cutoff Q need never have been queried. The actual minimum observed height may exceed the adversary's U. The inequality needed for a horizontal completion is that every observed height is at least U.
- Section 4.3 has two separate inductions. After the first suffix the ratio Q/P tends to zero. Check that the new left height remains large compared with the new right cutoff, even when a prefix contains no useful new price. The square-root choice of the retained height is used here.
- Section 5.1 reuses the letters for the current active contacts. For a proposed vertex check the steepest segments through the old endpoints and the direction of the coordinate change in the interval lemma. Verify that the lower construction still works if one contact is virtual. In the greedy sweep test the case when the maximum occurs at the boundary, and when the center has already been reached before all allotted prices are used.
- In the final part of Section 5 check the distinction between a deterministic adversary that sees prices as they arrive and a distribution chosen before randomized prices are known. The second precision construction uses unequal drops for its two children so the optimal *values* separate.

## What to check in Section 6

- In Theorem 9 a single split must work across the surviving random seeds. Check how a deterministic radius is chosen before revealing the answers, why a price exactly at the mean is allowed and why the last two rows change the optimal value even at a quota boundary. The theorem assumes real scores with no minimum separation.
- Theorem 10 adds knowledge of the row count alone. Check that the scale is chosen before the second price, that the two possible blocks have identical first answers and that the larger-quota construction can expose its exceptional score. The [Lean proofs](../formal/) cover Theorem 10 and the explicit two-price formula of Theorem 2. Compare the definitions of Rule, WithCount and Optimal to the intended problem.
- The worked example in the [introduction](README.md) only challenges the prescribed pair of prices. For the general lower bound the two inputs can depend on the deterministic procedure.

## Where Section 7 could fail

- Does the least new value and its one comparison bit identify a cell containing a minimizer? Include flat parts, both endpoints, a reflected query and ties at the mean. The theorem allows the coordinator to keep all dual values. No worker bandwidth claim follows.
- Pin the incoming derivative at a finite right endpoint. A straight chord from the new right point can change it. The mixture in Section 7.2 must leave the two endpoint heights fixed and make the incoming derivative at the new right point strictly smaller than the slope bound. Check the special case when the old and new slope bounds coincide.
- Test algorithms with discontinuous decisions. Perturbing a completed transcript could invalidate all subsequent queries. Here the affine map is fixed before simulating the continuation. The price cap also has to work uniformly before any future prices have been selected.
- Check that a larger parent cell really contains an extension of every smaller child class, with fixed replies outside the smaller cell. This step turns the two obstructions at a single second price into a bound for all second prices.
- Reproduce Table 2 from [three.py](three.py) and independently recalculate the maxima at both ends and at the interior stationary point. [check_three.py](check_three.py) converts each proposed obstruction into four lists with identical first two replies and tests the remaining price intervals. The interval proof and recursion have no Lean verification.

## Limits of the checks

The finite replays share assumptions with the paper. The algebra program asks Z3 to rule out counterexamples to specific real inequalities. It does not encode the entire information problem, the asymptotic induction or the literature review. The shape of the claimed result should be compared with work on one-dimensional convex search, inverse demand, expected shortfall, cutting planes, parallel search and curve approximation before asserting priority.


## Additional checks in version 5

Compare [the finite lower bounds](random.tex) with the [Lean definitions](../formal/Prices/Protocol.lean) and [probability theorem](../formal/Prices/Random.lean). The v5 proof counts successes recursively, replacing the earlier conditional bit argument. Check that the same plan is applied to both child lists during a batch, with a different continuation allowed only after all replies. Inspect whether the scalar success predicate is weak enough for all admissible procedures. Review the logarithmic conversions separately.

Run the [standalone witness audit](CERTIFICATES.md). The most useful independent checks would address realization of near-extremal transcripts with the prescribed left derivative, uniformity along changing states in the small-quota induction and the finite recursion. The Lean files do not establish those three arguments.
