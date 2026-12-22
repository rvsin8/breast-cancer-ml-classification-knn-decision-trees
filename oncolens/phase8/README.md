# Phase 8 · When can one review policy meet every deadline?

**Main result.** Under the one-affected-group model with perfect reviews, one policy optimizes every earlier-is-better discovery reward precisely when K = 1 or all groups large enough to contain K positives have equal size. Unequal feasible sizes create a conflict even between the first possible discovery and the first possible completion. This limits the scope of the Phase 7 information formula.

- [Classification and exact tradeoff](BOUNDARY.md) gives the proof and a five-case counterexample.
- [Novelty audit](PRIORITY.md) derives the information result using classical monotone coupling. No first-discovery claim is supported.
- [Lean proof](Joint.lean) and [proof guide](FORMAL.md) give a direct decision-tree proof of the sharp total over placements. The guide separates this from the written normalization and symmetry steps.
- [External checks](CLINICAL.md) analyze US diagnostic mammography, Japanese screening and three external cardiac cohorts. The one-group restriction failed for the examined mammography partitions. The ideal channel calculation is a scenario analysis. No actual signal or clinical intervention was validated.

## Reproduction

Run from this directory. Lean uses core imports only. See [lean-check.txt](lean-check.txt) for the exact build and output. Python checks used Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0.

```sh
lean -j1 -DElab.async=false Joint.lean
python crosscheck.py
python boundary.py
python price.py
python external.py
```

The last command downloads the [UCI archive](https://archive.ics.uci.edu/static/public/45/heart+disease.zip) and checks its SHA-256. Pass a local copy as the argument for an offline run. The BCSC counts are transcribed from the public table linked in the clinical report. J-START is a separate published-table comparison. No individual records are committed.

| Independent check | Result |
|---|---|
| [Labeled-tree optimization](crosscheck.txt) | 279 equal-size and 3,200 unequal-size comparisons with the placement-sum formula |
| [Two-deadline LP](boundary.txt) | 125 instances, five points per instance |
| [Oracle witness](price.txt) | 0.0053783 bits to reconcile two individually free goals in the five-case example |
| [External analysis](external.txt) | Score thresholds, subgroup denominators, tie bounds, exact finite counts and numerical channel costs |

The decision-tree check uses nondecreasing group sizes from 1 to 6, two to four groups, up to eight cases, all feasible K and every strictly increasing K-deadline vector. The LP check uses sizes 1 to 7, two to four groups, up to ten cases and K no larger than the smallest group. The clinical code checks all two-deadline outcome cells on populations up to nine by enumerating subsets, then compares feasible and dual costs at the reported optima.
