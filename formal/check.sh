#!/bin/sh
# Run in the pinned Lake project. Fail on warnings or extra proof axioms.
set -eu
cd "$(dirname "$0")"
lake exe cache get Mathlib.Data.Real.Sqrt Mathlib.Tactic.Linarith \
    Mathlib.Tactic.Positivity Mathlib.Tactic.FieldSimp Mathlib.Tactic.GCongr \
    Mathlib.Tactic.LinearCombination Mathlib.Topology.Order.IntermediateValue \
    Mathlib.Topology.Instances.Real.Lemmas Mathlib.Algebra.Order.BigOperators.Group.Finset \
    Mathlib.MeasureTheory.Integral.Bochner.Basic
lake build
output=$(lake env lean -DwarningAsError=true Prices.lean)
printf '%s\n' "$output"
for result in twoPricesSmall twoPricesLarge onePercent Optimal.unrestricted Batch.randomLower Sharp.update Sharp.cutoff Sharp.noSuffix Sharp.constructive; do
    printf '%s\n' "$output" | grep -Fxq "'Prices.$result' depends on axioms: [propext, Classical.choice, Quot.sound]" || {
        echo "Unexpected dependencies for Prices.$result" >&2
        exit 1
    }
done
