# Exploratory sensitivity analysis

The digit test favored the steering rules, but the lowest tested replay strength was best among mixtures. Repeat with 8 fresh seeds (6201–6208), both directions and memory banks of 64, 128, 512 and 2048 examples. Keep the draw at 64 examples per step in each domain. Within each (seed, direction) share the base checkpoint, new minibatches and nested memory banks. Use both the primary sign rule and the two-pass solver. Compare plain and replay at 0.05%, 0.1%, 0.25%, 0.5%, 1%, 2%, 3%, 5%, 7.5%, 10%, 20%, 30% and 50% strength. Examine mean test cross-entropy across both tasks after 96 steps.

For a particularly strong descriptive baseline report the best scalar replay fraction *on the same test results* for each bank. Also report every fraction. The choice of follow-up and endpoint reused the test set. These numbers are exploratory and should not be used as a clean estimate of a tuned baseline.
