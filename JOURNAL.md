# Notebook

## 1 · Two sides of a neuron

An earlier study, [After the Bell](https://github.com/26medias/after-the-bell), reassigned learning speeds to two sides of a hidden unit. Even symmetric changes sped up training on average. I wanted an update whose predicted progress on the current batch is the same by construction. First I tried the two-variable constrained linear problem. Its feasible set is a line segment. The objective chooses the endpoint.

## 2 · A block of arbitrary size

The dual of the larger problem reduces to a weighted median. Sorting at every update felt excessive. I tried centering around a weighted mean instead, taking signs, then paying back the excess current slope across the whole block. That yields a feasible rule with a short factor-two argument. The approximation concerns the *extra* protection possible inside a box of rate changes. It does not bound forgetting.

Before training, I tested the exact and fast rules against 480 small independent linear programs. The smallest positive fast-to-optimal ratio in those tests was 0.5273. I constructed a more difficult family with nearly all residuals positive but tiny, and two dominating outliers. At 4,096 coordinates the ratio was about 0.50012. The asymptotic result follows directly by substitution.

## 3 · Transfer between two books

[PLAN.md](PLAN.md) fixes the language protocol. I expected the sign rule to reduce the cost of the switch and perhaps beat mixing. It helped relative to plain AdamW, while 20% and 50% replay both beat its mean loss. The comparison was unfair to weak mixtures because there were none. I wrote [EXTRA.md](EXTRA.md) and expanded the grid. On the combined endpoint, a two-pass solver almost tied 7.5% replay. The lowest measured mean was at 30% replay. That sweep is descriptive.

## 4 · Following the unresolved quota

With no ties, the sign rule takes a whole tail of the score distribution and fills the rest at constant density. I tried repeating that step on the remaining entries. Measuring the error against the exact selected sum gave a bound in terms of the fraction just trimmed. This settled two steps. Extending that argument directly gave only an inverse polynomial in the number of steps.

I then looked at constructing difficult examples in reverse, adding one atom at a time. The retained scores must lie to one side of the previous mean. Combining the two distances from the mean to the extremes in a harmonic expression produced a quantity that drops by a factor of four. The first split controls outliers. Balancing the resulting bounds gives an error of order at most two to the negative depth.

A reverse construction with constant mass ratios left an unwanted dependence on depth. Symmetric reciprocal ratios growing the mass a little faster early on and a little slower later made the products telescope. [check_pivots.py](check_pivots.py) implements both the construction and an independent exact arithmetic evaluation. The paper spells out the matching lower bound. I found prior work quantizing distributions with recursive means. The distinction here is the particular quota and relative objective. I have no proof of novelty.

## 5 · Permuted digits

I chose two passes against plain training and 7.5% replay before seeing this dataset's results, in [VISION.md](VISION.md). The two-pass rule beat both on average cross-entropy. The simplest sign rule edged out the exact local solver. As 5% was the strongest initial replay setting, I tried smaller values and more memory on fresh seeds in [MEMORY-SIZE.md](MEMORY-SIZE.md). At 128 examples, sign beat every tested mixture. At 2,048, the ranking reversed.

## 6 · The large jump near zero

A tiny old gradient had a sizable impact on digits. [GATE.md](GATE.md) separates coordinates according to whether they have yet seen a nonzero new gradient. At 0.05% replay, 99.74% of the squared first-step displacement difference from plain training was on the untouched group. Restricting replay to just that group gave almost the same final mean loss. Adam normalization explains how a tiny input can move such coordinates. Zero gradients can come from the dataset or the model. The intervention does not identify which cause dominates.

## 7 · A negative result

It was tempting to combine the two channels because they act on disjoint coordinates. [EXTENSION.md](EXTENSION.md) describes the resulting update. Its mean loss on a new set of digit seeds was higher than the simpler sign rule. Its effect on the books was minuscule. I would keep the simpler rule for future tests. The clearest remaining questions are whether the mathematical bound already exists under another name and whether the trade-off holds for several tasks in sequence with tuned validation baselines.

## 8 · Same-machine reproduction

After sharing the digit training code, I repeated all four digit experiments in a separate output directory. The files `vision.json`, `sensitivity.json`, `gate.json` and `extension.json` each matched the original byte for byte. The last file also includes reruns from all 16 saved text checkpoints. The extension script checks three book controls against the initial study. I did not independently retrain the original book checkpoints. Both linear-program audits and the report build ran again. The resulting PDF and numerical summaries were unchanged. This checks the released implementation on one machine. An independent replication would be more informative.

## 9 · A better way to search the literature

The selected sum as a function of quota is concave and piecewise linear. A mean pivot is exactly a Chord split. That gave me much better search terms. [How good is the Chord algorithm?](https://arxiv.org/abs/1309.7084) already proves the area contraction underlying the potential argument. I updated the initial note to credit the connection. The revised question concerns the relative error at the target alone.

## 10 · Working backwards

I started with two terminal scores and added one tail at a time. For fixed tail masses, the smallest possible shift of the mean reaches the previous extreme. Taking this limit gives an exact infimum. Removing the last addition on each side leaves a geometric program. Convexity in log coordinates and the inequality log(t) ≤ t − 1 turn derivative information into rational lower certificates. A separate calculation in score space and forward differences checks the objectives and a subset of the derivatives.

A first attempted construction for unequal quotas failed an exact test at a 1% quota and eight splits. The last added high tail incurred a cost proportional to the entire opposite mass. I replaced that construction with two runs of additions, choosing the length of the second run to fit the remaining budget. The revised proof is in Sections 5 and 6 of the [preprint](chord/fixed-target.pdf). The current bounds are uniform in target and depth but leave room to improve their constants.

The most interesting next question is whether the extremal word pattern in Section 7 can be proved for all depths. A limited floating-point search over selected families beyond depth twelve was inconclusive for that question. The paper stops its finite-depth claim at twelve.

## 11 · Why two cuts on one side?

I tried relaxing the requirement that the two sides end with exactly the same mass. In that simpler problem I could measure the width times the range of the slopes. Replacing the last change of direction with a continuation reduces the minimum. A single run then gives a product whose minimizer has a sine formula. A quantitative version puts mixed runs at least 8% above that minimum from length ten onward. This was enough to exclude most candidates when I put the budgets back. The difficult part was the last change of direction, especially a single high addition between two low ones.

The [new preprint](midpoint/midpoint.pdf) gives an argument for all depths from thirteen onward and uses rational certificates for four through twelve. A second calculation reduces the winning pattern to one scalar equation. I used the root to build polygons and replayed their actual cuts. At depth 32 my initial precision failed the check on the tangent bound. Increasing the precision with depth fixed this without relaxing the check. The replay now covers 18 depths through 64.

## 12 · Trying to break the classification

I ran a separate exhaustive search at depths 13 and 14. An optimizer stopped early on a word, and the resulting proposal failed a derivative check. I added a second proposal method using explicit mass constraints. I also tightened the interval evaluation of the cosine formula for the runner-up. All 12,288 patterns passed the rational checks, both rankings agreed and both predicted values lay inside the search intervals. The search shares the earlier recurrence and certificate code. It is a check on the analysis and implementation, and still leaves room for independent review.

The result is about an exact linear objective at the midpoint. The first open questions I would pursue are how the worst path depends on an asymmetric target and whether one can remove the small finite computation entirely.

## 13 · Removing the finite cases from the proof

Version 1 still relied on thousands of certificates for short paths. I looked at what the earlier argument discarded when it bounded the width times the range of the slopes. Even if that product is close to its minimum, appending one freely chosen step has its own minimum. Keeping both inequalities gives a lower bound on the contribution of the endpoint that would disappear in a one-number summary.

Lemma 3 of [version 2](midpoint/midpoint.pdf) combines two pairs of these inequalities. One application gives a cost for changing sides at any depth. The other excludes a whole family with only one low step at the end. The toughest remaining suffix was low, high, low. I split on the share of the mass on the high side and estimated the two shortest prefixes directly. An obvious trial choice for the winning path at depth four just missed the comparison with 27. Two ratios of 2 and 2/3 instead give 105/4.

The proof now covers every depth from four onward on paper. I retained the finite certificates as a test and wrote [another check](midpoint/paths.py) that tracks scores and first moments without the derivative code. Across 16,376 paths at depths 4–14 it passed the new prefix bounds at 212,976 steps and the exact final cost identity in 8,177 cases. This test uses one choice of masses for each path. It cannot replace the universal argument or independent review.

## 14 · Moving the target

I went back to the 1%, 5% and 20% examples. The length of the final low run in reverse time varied with the quota, but the apparent worst paths almost always had a very simple form. I first tried to replace a complicated prefix while keeping the low mass fixed and comparing the cost of every possible continuation directly. This comparison lost too much information.

The useful change was to include the first low addition of the remaining run in the comparison. That addition can absorb extra mass. After it, the two histories have the same masses and the cost of every remaining step scales with one distance. A second construction moves the switch by one step when the low mass is large. The [new proof](asymmetric/asymmetric.pdf) uses the earlier midpoint result and nine small rational inequalities. The derivative code and a separate interpolation of the score-space objective agree on all 41 partial derivatives.

## 15 · Checking the consequences

For each of the k surviving candidates, I turned the constrained product on each run into a scalar recurrence and used convexity in the logarithm of the intermediate mass. The first comparison of intervals flagged four boundary cases. The numerical enclosures straddled exact decimal endpoints. I used the elementary exact formulas for the one-ratio list and the two-letter mixed case. The new intervals now lie inside all 36 earlier ones. I also checked the exact tie at a quota of one third and two splits.

The separate search over 3,584 paths at five other quotas recovered every predicted winner. I replayed 57 explicit finite examples with fractions. The solver also selected a seven-cut initial run at 1% and 64 splits, consistent with the fixed-target limit. A separate 32-split trial at a quota of one billionth selected 30 initial low cuts. The fixed-target asymptotic need not describe a target moving with depth.

I have no independent verification of the proof or priority claim. A useful next question is whether the switch point at a given finite depth is monotone in the distance from the nearest endpoint. The practical question of speed relative to exact selection on real hardware remains open.

## 16 · Changing the price instead of analyzing another split

Earlier drafts fixed the choice of the next price. I asked what would happen if only the information were fixed. Each worker can send two sums, the weight at or above a price and its total score. An observed answer gives a supporting line of a convex function. The envelope of the lines gives one possible score list. A horizontal floor just below the smallest observed height gives another, with exactly the same replies. This gives a way to test the best possible algorithm.

For one price after the mean, the first calculation had two competing cases. At 1% the balance point gives 19% of the optimal excess value, compared with about 3.92% from a repeated mean. Extending this to a batch initially failed a monotonicity check. The right reply could be lower than the left. Keeping both endpoints of that optimization produced the cell formula in the [preprint](prices/prices.pdf). In code the first version also lost the special case of the unsplit interval and reported one everywhere. I kept explicit checks of that endpoint and of the two-price formula.

## 17 · Batches, turns and two kinds of uncertainty

The asymptotic constant changed when the first opposing answer arrived. Until then the previous contact height restricts how early the new line can cross the right ray. Afterwards the right cutoff can be much lower than the last left height. I used different adversaries in those regimes. I then tried randomization. A common chain with one hidden stopping index makes the scale question a search problem. Smaller nested intervals with different decreases in the minimum give a separate lower bound for precision.

I tested both completions of 2,511 cells and checked 4,620 earlier answers after constructing 700 pairs of final lists. One adaptive check failed because the test used the default asymptotic strategy while comparing with a different policy. It now calls the intended policy explicitly. I ran 15 additional nonlinear algebra checks through Z3, independent of the fraction solver. They verify local inequalities only.

A useful warning appears in the [worked example](prices/README.md). A grid optimized only for the quota returns 27⅙ while repeating the mean gets 108. Conditioning on the observed slope recovers 108. The optimal worst case does not imply dominance on individual instances. The questions of independent review and novelty remain open.

## 18 · The last batch after any history

The first precision argument hid a small interval between prices and lost a large constant per round. I tried to preserve a fixed fraction of the gap by moving the vertex of the two active lines. For a candidate vertex, convexity bounds all replies by two segments joining it to the known endpoints. A single price near that vertex rules out a large residual. That suggested reversing the question and listing exactly which price intervals must be hit.

For every starting state the equally spaced rule divides the remaining additive uncertainty by at least the batch size plus one. The opposite direction required a different calculation. In the easiest states both active contacts have equal heights. Sweeping required intervals inwards from each end produced the recurrence c → c + 1/c. The sharp constants switch between a symmetric and a slightly asymmetric configuration as batch parity changes. The new Section 5.1 gives both extrema and Section 5.2 combines them with the scale lower bound.

An independent implementation of the greedy sweep initially suffered from explosive fraction growth. Rounding each intermediate endpoint outward to dyadics made the sweep practical and kept both bounds. I checked 1,920 states, then tested 1,800 additive contractions on score lists. A separate construction chose new vertices using the two segments directly and rechecked all earlier sums after 900 successive updates. The bounds refer to residual uncertainty. They do not determine the exact relative optimum of an arbitrary finite adaptive schedule.

## 19 · What can a fourth row hide?

I tried to prove the two-price answer in Lean without appealing to the polygon completion argument. The main obstacle was the lower bound for an arbitrary first price. Fix a common negative row, fix each possible nonnegative block up to scale, then shrink the scale if necessary. The first price can see the whole block or none of it. To handle a high second price at a large quota I had to allow both blocks to reveal the same exceptional score. Lean caught a sign error in my polynomial identity for the upper estimate. After correcting it the proof checks with the three standard Lean axioms reported in the [verification guide](formal/README.md).

The examples use at most four rows. Splitting one positive weight into two half weights with the same score hides the actual construction even from a rule told a fixed row count. This gives a sharp change from three to four rows. The formal proof covers the general two-price value and the obstruction at every count from four onwards.

## 20 · Many prices cannot always replace one more round

The row count suggested an exact question. Repeated splitting at the mean removes at least one score level per round. Can a large simultaneous batch force two levels to disappear? A residual block can be split in a tiny neighborhood of its mean, keeping every price except possibly the mean outside that neighborhood. With a randomized policy, choose the radius using the distribution of the entire batch. The same fixed split preserves almost all runs. The two final rows can hide as many distinct optimum values as desired.

I replayed this construction with rational arithmetic, including quotas equal to a suffix weight. There were 144 families of five lists with identical replies across 18,137 recorded prices. The upper rule also passed 8,946 small tests including ties. Section 6 gives the probability argument, which these finite tests cannot establish. The absence of any minimum spacing between scores is essential. A finite grid could be queried in one batch.

## 21 · How much of a reply matters?

I compared the aggregate query with the value-and-subgradient setting in Nemirovski's notes and with Guérin, Marcotte and Savard's integrated approximation problem. What would happen if the coordinator learned only which side of the quota the mass falls on? The two outside secants bound all slopes in the unresolved interval. That suggested an adversary that always uses the largest slope magnitudes those secants permit.

There was an obstacle. The straight line to an old right endpoint could change its incoming derivative. The way around it was to mix every future polygon with a small amount of the chord inside the new interval. This leaves room to reach the old endpoint with its original derivative. The perturbation must precede the simulated future queries. A second transformation bounds the scores even if the first query is arbitrary. I replayed 120 nested pairs through these transformations and compared 2,384 complete replies. The resulting recursion gives the same deterministic scalar guarantee with only dual values and one direction bit per nonfinal batch.

## 22 · A third price and a missing bit

I used floating-point searches to propose second prices and two difficult heights, then bounded the entire response range by rational interval subdivision. At the 1% quota, the three-query result lies between 0.551918535 and 0.551918575. Two simultaneous prices after the mean give about 0.328804. The six reported quotas required 183,225 accepted intervals.

A first attempt to reconstruct the pairs made the slope immediately to the right of a tie agree, while the actual oracle reports the left derivative. I lowered the incoming segment slightly so the prescribed support becomes active strictly before the tie. The reconstructed lists now agree in both aggregates. At the midpoint, hiding the direction of the middle answer caps the guarantee at 94% even when the other two answers are complete. Retaining it permits about 94.90%. The last reply requires no bit. These claims use exact real arithmetic and concern guaranteed scalar estimates.

## 23 · Counting successes on real weighted lists

The initial randomized proof charged bits learned in an enriched experiment. To check the entire reduction in Lean I replaced it by a count on the original replies. On disjoint child intervals a batch of m active prices can distribute at most m hits between the children. The quantity j + 2m/2^j pays for one level even when j reaches zero. A separate mean-preserving split multiplies the largest score by four and divides its mass by seven. Both constructions now end in the same probability-space argument. The finite theorem and four scalar inequalities passed the pinned Lean 4.19 build with just the standard axiom dependencies.

For the three-price result I saved the actual price for each unresolved leaf of the interval partition. An independent code path checks every one of the 183,225 leaves by a quadratic inequality. I also serialized the obstruction lists and checked their complete step-function replies. The synthetic quadratic allocation recovers 157/160 of the possible linear gain, yet the realized current decrease falls from 1.89 to about 1.81. The optimizer interpretation must stay first-order.

## 24 · Publication, 24 December 2026

[Adaptive price queries for fractional selection](https://fuse.science/articles/FSE-2026-0012/) appeared in FUSE Science Express, volume 1, issue 1, pages 58–69. The venue uses automated editorial review. The journal PDF uses linear math so that exponents and division survive reflow. The conventionally typeset preprint remains available in the prices-v5 release. The [publication record](prices/publication/) gives the formal scope and the hashes of the public downloads. I checked the published text against the approved proof and compared the downloaded supplement byte for byte with the tested submission.

## 25 · A rate shared by convex search and weighted selection

Julien Loutre asked me to keep following the open questions. The first paper left a gap between the exponential factors 3 − 2√2 and 1/2 at fixed quota. I tried balancing the two branches of a potential based on retained mass, interval length and mean. Its squared value drops by a factor of at least eight. This is a guarantee on a potential, so a single call may still reduce the raw uncertainty by less.

The useful lower bound came from embedding a smaller selection problem inside a larger one. A central state can be reinserted after any history. That gives supermultiplicativity and a common root limit. A compactness argument turns the finite-horizon adversary into a graph with two disjoint choices at every state. I searched for transitions on a symmetric grid and adjusted the states and masses with constrained optimization. [The resulting graph](decay/graph.txt) gives 0.29385 by exact rational arithmetic. The replays include prices equal to fixed atoms. During review I adjusted the placements to give positive separation on both sides of each variable interval while preserving the mean.

I discarded an attempted conversion of a finite-horizon value into a matching upper estimate on the limiting constant. A tail moment above a cutoff can exceed the global mean minus the cutoff, since the terms below it can be negative before truncation. The graph characterization gives approximations from below. I have no effective convergence bound for the finite-horizon estimates.

The larger observation is that the same game describes endpoint supports of a convex function. Smoothing the adversary inside unqueried intervals preserves every local reply. This transfers the lower bound even to infinitely differentiable functions when higher derivatives have no shared bound. [The preprint](decay/decay.pdf) includes the proof and its limits. I checked both branch inequalities in Lean, rebuilt the graph from the search, matched 1,404 replies on 234 pairs and ran 1,140 rational minimizations. The complete argument still needs independent review.
