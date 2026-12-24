# Research log for price queries

## Starting question, 24 December 2026

The three Chord notes ask what a particular rule guarantees. If the budget counts aggregate replies, what could the best rule guarantee? Study deterministic certified relative gain first. The score list is only accessible by querying the mass and total above a threshold. Total weight and mean are known. No extrema, score grid or item count.

Center and scale to quota 1, residual B >= 1. The dual is a convex polygon F with exterior rays -Bx and x. Support slopes give 1 minus selected mass. Interpolate the two sets at the minimum of the tangent model to implement the certified value. A horizontal cut just below the smallest reply raises the optimum without changing replies.

Initial targets for verification

* Two prices. Query the mean then t times the value there divided by the outgoing exterior slope, in the descent direction. Balance 4t/(1+t)^2 with min(alpha/t, 1-(1-alpha)t). Candidate exact value 2 sqrt(alpha)-alpha through 1/4 then the cubic branch. Prove both directions using jumps of slopes, preserve left derivatives on the adversary.
* More prices. With lower and upper L,U, query where the shallower supporting arm has value U times min(sqrt(L/U),(2L/U+1)/3). Check both signs. Expect log log(1/alpha) plus log(1/epsilon) queries. Compare with repeated mean splits, whose cost is logarithmic in 1/alpha at fixed accuracy.
* Fixed r remaining queries, alpha going to zero. Predict (4^r alpha)^(1/2^r). Until a positive response, aim at sqrt(L U)/2^r on the free right ray. After that use square roots. For the converse maintain a left contact (u,P,-q), right cutoff Q, L = (P+q u)/(1+q). Post to the right of the chosen target and get the exterior ray. To its left, return a flatter line through u keeping at least half of P when Q=P, or a fraction sqrt(Q/P) when Q/P vanishes. Check virtual contact consistency carefully.
* Try parallel rounds after the first query. Geometric price spacing and empty intervals suggest replacing 2^r by the product of (batch size + 1). Look for sharper constants and limits of randomization.
* Precision. Nest one of two disjoint child intervals with equal endpoint heights. Make shoulders convex and leave the last interval flat or V shaped. Improve constants if possible.

Open issues include novelty relative to one-dimensional convex minimization and order statistics, how to handle unrestricted first queries and ties, and which output model supports lower bounds. Keep the claim specific to aggregate certificates.

## A fixed input distribution

For randomization use a common left chain through x_j = alpha R^j, h_j = 1/(2 R^j), beginning at (0,1), initial slope -1/(2 alpha). Instance j keeps the chain to x_j and extends the incoming line until it hits the right ray y. At x_j the incoming slope magnitude is at least h_j/x_j, so the hit lies in (x_j,2x_j]. Stop before h_j < 2 x_j. A price sees either a common chain reply, the exterior, or one identifiable index. Each batch of b prices isolates at most b indices plus b+1 comparison cells. Separated optima let a leaf guess one remaining index. Bound success on a uniform input by (2 product(b+1)-1)/N even if outputs are sometimes wrong. For precision extend disjoint nested intervals to a random binary path, each query learns a bounded expected number of bits under closed-interval tie handling.

## General batch law

Write m for the number of batches AFTER the mean and D for the product of (b+1). Predict (4^m alpha)^(1/D) with sharp constant for any fixed schedule. Let rho=(4^m w)^(1/(b+1)) and place b prices on the free arm at heights w/rho^i times P. A negative last reply keeps the one-sided recurrence with gain factor four. Any positive reply gives at least rho and switches the algorithm to geometric spacing. Conversely find the first ordered question above its designated height, answer everything from there with the free ray, and support all earlier ones by a line keeping a vanishing fraction of P which dominates that height. This makes the residual state have Q/P tending to zero. There geometric spacing gives the sharp constant one. If all prices are lower, keep half of P.

For precision use both arms and equally spaced heights, then any two adjacent opposing replies bound the remaining loss by one spacing. In the two central cells use a query at the vertex. For randomized precision, allow two different decrements at each binary branch to separate optimal values. Each batch can reveal at most log2(b)+O(1) expected bits by deferred decisions.

## Exact single batch candidate

Ordered normalized prices between 0 and 1 partition into gaps [s,t]. If s>0 returned negative slope -c with P=F(s), then P>=max(s,1-qs), c<=(1-P)/s. A positive reply at t has height H>=t. Lower bound via line of slope 1 at t gives [P+c(s+H-t)]/[(1+c) min(P,H)]. Minimize H at max(P,t). Since s+H-t<=P there, c=(1-P)/s is worst. For P<=t minimize s/[P(1-P+s)], for P>=t minimize 1-(1-P)(t-s)/[P(1-P+s)]. Thus P* is min(t,(1+s)/2) clipped below at 1-qs. Attain with left line through zero price of slope -c and right line y if P<=t or line of slope approaching 1 through (t,P) otherwise. The first gap has the old two-price positive bound. Last gap t=1 uses only right exterior. Check worst gap monotonicity by adding prices or differentiating, optimize by greedy covering. Works for any finite batch size conditional on known mean response, q near B gives unconditional result.

Correction while checking the previous argument. When P>t and P+c(s-t)<0, H=t wins even for P>t. Minimize over both H=t and H=max(P,t). The two functions of P for P>=t are increasing, so the same P* is valid. If P*=1-qs>t use min(lambda/t,1-(1-lambda)(t-s)/(1-qs)). This restores monotonicity. When t<=P* with P*>t and lambda/t is active, right line y is feasible because qt>=1 implies t>lambda.

## Many prices

The diagonal loss per unit length tends to h(s)=(1-lambda)/(1-qs) for s<lambda, and (1-s)/s above. The integral gives (1+lambda) log(1/lambda)-1+lambda as the conjectured leading loss times (batch size + 1). For any fixed number of rounds and growing batch sizes, disjoint children with slopes retained at a constant fraction yield deterministic lower errors c^m/D. Children can be anywhere in the middle two thirds with width proportional to 1/(b+1). Their shoulders may reveal their location after that batch is answered. This is allowed in an adaptive deterministic adversary.

The initial solver treated [0,1] as a 0/0 boundary, caught by its output of 1 at all quotas. The correct value is lambda. Rechecking against weighted examples and the closed form.

## Uniform in arbitrary schedules

Geometric spacing on the shallower arm gives at least min(w^(1/(b+1)),7/16) with no asymptotic assumptions. The exceptional first price has height v <= sqrt(w), and w+(1-v)/2 >= 7/16. The adaptive adversary keeps at least half P, never gives up more than factor four times the same root regardless of batch size. The product of accumulated constants is at most sixteen. For precision, geometric spacing on both arms including a query at the vertex gives w^(1/n), n=floor((b+1)/2). For b=1,2 the single-price improvement gives w^(2/3). Hence a universal power 1/3 of D in the denominator suffices. On fixed schedules use the sharp initial asymptotic. The two-stage random lower examples cover scale and precision separately.

## Version 2

The first nested-interval precision estimate can be improved by using every feasible vertex of the updated tangent model. This yields an exact interval test for one remaining batch and a new recurrence for the sharp extremal states. See Section 5 of the revised paper, the proof review guide and journal entry 18. The empirical comparisons in Section 6 use the code in the same release.
