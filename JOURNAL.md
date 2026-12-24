# Notebook

## 1 · Two sides of a neuron

An earlier study, [After the Bell](https://github.com/26medias/after-the-bell), reassigned learning speeds to two sides of a hidden unit. Even symmetric changes sped up training on average. I wanted an update whose predicted progress on the current batch is the same by construction. First I tried the two-variable constrained linear problem. Its feasible set is a line segment. The objective chooses the endpoint.

## 2 · A block of arbitrary size

The dual of the larger problem reduces to a weighted median. Sorting at every update felt excessive. I tried centering around a weighted mean instead, taking signs, then paying back the excess current slope across the whole block. That yields a feasible rule with a short factor-two argument. The approximation concerns the *extra* protection possible inside a box of rate changes. It does not bound forgetting.

Before training, I tested the exact and fast rules against 480 small independent linear programs. The smallest positive fast-to-optimal ratio in those tests was 0.5273. I constructed a more difficult family with nearly all residuals positive but tiny, and two dominating outliers. At 4,096 coordinates the ratio was about 0.50012. The asymptotic result follows directly by substitution.
