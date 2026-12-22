# Phase 7 · What information would make a review target possible?

Suppose 100 records predicted negative include four missed positives. Only 20 records can be reviewed. How informative would an extra measurement have to be to find **all four with probability at least 95% for every possible placement**?

| Assumptions about the four misses | Optimal probability without a signal | Minimum extra channel capacity |
|---|---:|---:|
| All in one unknown group among four equal groups | 9.5751% | 2.9362 bits |
| Anywhere among the 100 records | 0.1236% | 8.8913 bits |

These are synthetic limits under perfect review. Phase 6 found reasons to question the first assumption. A channel can use randomization and see the hidden truth. Its capacity measures information across possible placements. It cannot tell us how many images, biopsies or clinical tests to order.

## Results

- [Proofs and examples](INFORMATION.md) derive the exact capacity for one target, a joint optimization for several targets, and a separate fixed-length advice theorem. For the binary target, compute the best worst-case probability v before acquiring information. If the target exceeds v, its binary relative entropy from v is necessary and sufficient. This remains true with unequal groups.
- [Priority audit](PRIORITY.md) identifies a direct precedent for certainty and explains why the joint search application remains a candidate for further review.
- [Minimax.lean](Minimax.lean) starts from executable binary review trees. Legal plans respect the budget and cannot revisit a case. Mixtures are uniform lists with repeats, representing rational probabilities. Natural-valued rewards can encode a scaled finite rational objective after shifting it to be nonnegative.
- [Advice.lean](Advice.lean) proves both directions between an adaptive first-hit guarantee and a family of blocks hitting all worlds. The arithmetic conversion to word length is in the paper.

## Verification boundary

The Bellman recursion maximizes total utility over the supplied list of worlds. Each possible query splits the continuation payoff by the observed label. A world inconsistent with a branch gets zero utility in that branch. Stopping is always available. The upper bound applies without symmetry. For equality, valueAll requires a list of legal injective relabelings whose action on each world reproduces the same world list up to permutation. Randomizing a maximizing tree over this list equalizes its reward. The list must include equal replication when many relabelings give the same world. Divide total utility by the length of the world list to obtain the value.

Two concrete theorems check upper bounds and attaining strategies directly for two groups of three with two positives in one group. Finding both has value 1/2 with three reviews and 5/6 with four. These examples require no external symmetry proof.

The general recursion avoids any transcript assumption. A symbolic Lean proof identifying that recursion with the Phase 4 order-statistic expression for every group size, count and budget remains open. The information inequalities and convex duality are written proofs. The numerical checks below do not certify them.

## Reproduce from this directory

Run each Lean file independently with the Lean standard library. See [lean-check.txt](lean-check.txt) for build details and checked statements. Python checks used Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.

```sh
lean -j1 -DElab.async=false Minimax.lean
lean -j1 -DElab.async=false Advice.lean
python info.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python projection.py
```

[Counting checks](results.txt) compare the combinatorial formula with explicit subsets and check 62 tilted channels with exact rational arithmetic. Logarithms use floating point. [Independent optimization](projection.txt) enumerates two-query policies on six cases, drops dominated outcome vectors, then optimizes the channel rows and a common reference distribution for targets of 92% for one hit and 40% for both. The predicted and optimized costs agree within 10⁻⁶ bits. Solver output may vary slightly.
