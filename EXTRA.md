# Exploratory checks after the language study

The first comparison favored simple replay on the average of both losses. The approximate update was closer to plain training on the new work. To check whether that is just weak replay, repeat the same adaptation with old-gradient mixture weights 0.5%, 1%, 2%, 3%, 5%, 7.5%, 10%, 15% and 30%. These comparisons reuse checkpoints and test data. They are descriptive. Plot the whole trade-off.

Two new methods use one more mean pivot. Try a second pass and a three-pass version at the original radius and block size. Also try the two-pass rule on top of 5% replay. In that combination build Adam's proposal from mixed gradients and preserve the new-batch slope of that mixed proposal. The comparison with 5% replay isolates the change. These are post-hoc interventions, with no change to PLAN.md.
