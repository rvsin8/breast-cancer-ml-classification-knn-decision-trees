# Phase 9 · When discovery deadlines conflict

[Eight-page manuscript](Discovery-Deadlines.pdf) · [Text version](manuscript.md) · [Adversarial review](REVIEW.md) · [Priority audit](PRIORITY.md) · [Lean scope](FORMAL.md)

The original one-affected-group theorem survived the adversarial check. With several affected groups, optimizing first discovery and earliest completion can be insufficient to optimize intermediate discoveries. Example: one positive among two and two among four. You can guarantee one discovery by review two, or two by review four. No single policy guarantees both. One extra review suffices.

The manuscript gives an exact allocation and dual frontier for arbitrary allowed count vectors with fixed total K. For known group counts it gives a separate optimal-delay recurrence and a necessary and sufficient condition for zero delay. It distinguishes certainty, probability and expected reward. No priority or clinical deployment claim is made.

## Verification

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0 for the computation. The PDF renderer uses ReportLab 4.4.10 and the DejaVu fonts at the standard Debian paths. The checked Lean build is recorded in [lean-check.txt](lean-check.txt).

```sh
sh check.sh
lean -j1 -DElab.async=false Trees.lean
lean -j1 -DElab.async=false Game.lean
python3 render.py
```

| Program | Coverage |
|---|---|
| [hostile.py](hostile.py) | Full trees, both continuations. 649 LP comparisons over 59 instances. |
| [multi.py](multi.py) | 608 families containing a distributed placement, 2,432 primal and 1,824 dual comparisons against labeled choices. |
| [certainty.py](certainty.py) | 1,655 known-count instances. Independent decision-tree and subset computations of optimal additive delay. |
| [conflicts.py](conflicts.py) | Rational dynamic programming for stochastic counterexamples. |

The multi-group grid uses the six size vectors in the script, total K from two through four when below roster size, and the full, singleton and pair families generated there. The certainty grid uses two to four groups, sizes up to seven, at most eleven cases and every strictly positive count up to each group size. The counts describe this grid only. The scripts do not use patient data. See [Phase 8](../phase8/CLINICAL.md) for the retrospective clinical context.

The draft is intended for technical review. The strongest precedent is weighted incremental knapsack. The exact scope of prior results on additive delays and the bridge from adaptive search require specialist review before claiming originality.
