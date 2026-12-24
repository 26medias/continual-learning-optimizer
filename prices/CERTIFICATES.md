# Auditing the exact numerical claims

Run `python3 -S audit.py` here. The verifier uses standard Python with assertions enabled. It reads the four JSON files without importing any project module. Fractions are exact integers, decimal strings or numerator/denominator strings. Run `python3 -S export.py` to regenerate them from the solvers. [formulas.txt](formulas.txt) is a plain-text guide to all 22 numbered displays.

## Table 1

Each entry in [table1.json](table1.json) gives the quota fraction, batch size, lower and upper bounds and grids including zero and the virtual endpoint one. The zero column is exact. All cells of the achieve grid pass at the lower bound. Each successive pair of the exclude grid fails at the upper bound. By monotonicity under shrinking a cell, every actual reachable endpoint must fall short of the corresponding failing endpoint. The last failure at one excludes the entire batch.

## Table 2

Each row in [table2.json](table2.json) contains the second price, center, two bounds, and two cells R and L. The height interval begins at max(t,1-Bt) and ends at 1 on the right or 1+t on the left. The tree is in preorder. A plus sign splits at the exact midpoint, visiting the lower child first. A minus sign means the entire interval already has L >= rU under the widened bounds. A token of the form i:p gives an exact price with hexadecimal numerator i and denominator 2^p, where p is decimal.

The checker verifies the complete partition and every price by minimizing a quadratic. This avoids the square roots used to find the prices. At the upper bound each cell includes a height H and two pairs of weighted lists. All four agree at the first two prices. For each pair, the checker sorts the scores and computes the complete range in which replies can differ. Those two ranges are disjoint and neither pair admits one successful output. The extension to other second prices uses the nesting proof in Section 7.

## Sharp constants

[constant.json](constant.json) uses units in which U=1. It covers two regimes, four batch sizes, four remaining depths and three rational scales. For each prefix length i starting at zero, a branch stores delta, Q', a floor on P', a ceiling on the new crossing and their implied ratio bound. The last branch has empty suffix. In the free regime the constructive field bounds the improvement using v_b-w <= Delta <= v_b. The separate Lean file Sharp.lean checks four real inequalities for general parameters. The passage to a fixed-schedule limit is in Section 4.3.

[range.json](range.json) gives the minimizing split, S and a rational bracket around the smaller root for n from 1 through 16. The below and above fields contain directed outer-to-inner sweeps in each arm. Downward bounds that still fail rule out a price. Upward bounds that pass give feasibility. The hard field contains downward bounds for a state within one millionth of the worst envelope. The audit compares the interior extremum by squaring with a sign check and checks endpoint maxima exactly. Section 5.1 proves the universal envelope.

These tests certify numerical inequalities under the analytic reductions. They do not establish those reductions or prove an asymptotic result by extrapolation.
