# Equal-slope updates · local protocol

Written after the mathematical and linear-program checks and before language-model training. No external registration.

Can we steer a given descent proposal toward protecting a reference loss while preserving its linear prediction on the current minibatch? Test that local result separately from the empirical question of whether a learner retains a previous skill over repeated finite steps.

## Language model

Use one English and one French public-domain work, Project Gutenberg 1342 and 5097. Remove the boilerplate, normalize line endings, split by byte position into an 85% training prefix, a 5% gap and 10% test suffix. Train a small byte-level causal Transformer from scratch on A, then switch to B. Run both directions and eight independent seed pairs. Start all adaptation methods from the same trained weights for a seed and direction. Reset optimizer state at the switch. Pair B minibatches, a memory of 32 old windows of 96 targets each, and test windows across methods.

Use two blocks of width 96, four attention heads, a 256-channel gated feedforward, and context 96. Pretrain 640 steps at 0.001 with 16 windows per batch. Adapt 96 steps at 0.0005. Use bias-corrected Adam with decay applied separately and identically. Measure at switch and after 8, 24, 48 and 96 steps. No test feedback. Compare at step 96 even if earlier results look better.

Primary rule uses the unsorted formula on consecutive blocks of 128 parameters at radius 0.8, retaining the raw new-task Adam state. Other arms are plain AdamW, mixing 20% and 50% old gradient into Adam's input, projecting a conflicting Adam direction away from the old gradient, a reference-gradient component orthogonal to the current gradient matched to the perturbation norm of our rule, the exact bounded optimizer, and an inverted-sign diagnostic. Use the same number of old/new gradient evaluations across the controlled arms. Plain training computes the old gradient for instrumentation but ignores it. The editing constraint only applies to our proposed rules. Competitors may change the current predicted slope.

The primary end point is mean held-out bits per byte across the two domains. Lower is better. Also report both domains separately. Compare fast minus plain, 20% replay, 50% replay and exact. Report every comparator and both directions. Report paired 95% percentile intervals over 10,000 bootstrap resamples of seed pairs, conditional on these two works. Include measured time, perturbation size and numerical errors. This is a small stress test of one hyperparameter setting, not a claim about large language models or all replay strengths.
