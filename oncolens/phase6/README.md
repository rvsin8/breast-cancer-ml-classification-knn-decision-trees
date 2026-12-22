# OncoLens • Phase 6
**What can an adaptive review queue guarantee when the distribution of errors is uncertain?**

The certainty problem has an exact answer for arbitrary allowed group counts. The evidence does not support treating a single hidden group as a general clinical assumption.

- [Three sharp budget results and proofs](MATH.md) cover known counts, unknown active groups with heterogeneous yields, and unrestricted families of count vectors.
- [Empirical audit](CLINICAL.md) separates published radiology review findings, recorded low-category assessments and out-of-fold model errors.
- [Lean scope and remaining boundary](FORMAL.md) explains the two formal models.
- [Budget checker](bounds.py) and [policy replay checker](bridge.py) test the written reductions independently on small games.
- [Clustering results](clustering.csv) record every group count. The breakdown field uses group=malignant/eligible. Labels −1 indicate missing measurements.

## Reproduce
From this directory use Python 3.12 with the versions in ../requirements.txt and pandas 2.2.3. No network is needed. The study reuses the public data and model implementation from Phase 3.

```sh
python bounds.py
python bridge.py
python frontier.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python clinical.py
python evidence.py
lean Policies.lean
lean Game.lean
```

The first check compares 1,125 known-count and 840 binary-yield instances to the general recursion, then compares 745 unknown-assignment instances with a solver branching on every individual identity and feasible full placement. Group sizes range from one to five with two or three groups and at most seven items in total. The different checks may overlap. The replay checker tests the cyclic policy and ten seeded history-dependent policies on all fixed placements for two to four groups of sizes one to six and every positive count in one active group. The 11,880 entries are finite checks, not a general proof. Results are in [checks.txt](checks.txt), [evidence.txt](evidence.txt) and [lean-check.txt](lean-check.txt).

## Interpretation
The worst-case guarantee concerns one batch with fixed hidden labels, unit costs and perfect immediate reviews. Eventual counts are unavailable at triage. Supply a defensible family of count vectors before using the mathematical guarantee. Nothing here validates a clinical decision rule or establishes research priority.
