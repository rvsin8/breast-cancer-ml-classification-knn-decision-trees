# Breast Cancer Wisconsin: exploratory classifier comparison

[Read the model and data card](MODEL_CARD.md) for intended use, split limitations and the validation boundary.

## What the comparison shows

The original notebook used one holdout from a Kaggle CSV that is no longer available in this repository. Its saved scores were 95.61% accuracy for KNN and 92.98% for the tree. Their saved confusion matrices can be reproduced from the packaged Wisconsin Diagnostic Breast Cancer dataset. The files' exact identity remains unverified.

The [versioned teaching experiment](evidence/v1.0.0/repeated_cv.json) uses the 569 rows and 30 features packaged with scikit-learn. Malignant is the positive class (212 rows). Both models see the same training and test partitions. Each row is held out once per repeat across 10 repeats of five folds.

| Mean across repeats | KNN, k = 5 | Decision tree |
|---|---:|---:|
| Accuracy | 96.57% | 92.99% |
| Malignant sensitivity | 92.59% | 90.71% |
| Specificity | 98.94% | 94.34% |
| False negatives per repeat | 15.7 | 19.7 |

**Where did the difference come from?** In the first repeat both models were correct on 511 rows and both missed 14. KNN alone got 37 right, and the tree alone got 7 right. [Paired counts](evidence/v1.0.0/paired.json) are available for each repeat. These are repeated internal comparisons on one dataset. They cannot establish performance on new patients or support clinical decisions.

## Verify the archive

Use Python 3.12 in a clean environment.

```bash
python -m pip install -r requirements-replay.txt
python -B -m unittest discover -s tests -v
python -B -m experiments.verify_release
```

The verifier reconstructs the splits with a separate loop, refits both models, recomputes confusion counts and pairwise ROC-AUC, and checks paired errors. It also replays the original runner and compares all statistical outputs, including intervals and confidence diagnostics, to absolute tolerance 1e-12. The workflow exercises both dependency files. The archive records the versions that produced it. This cross-check shares scikit-learn and the underlying observations.

### Reproducible evaluation

The original notebook expects `data/data.csv`. To run it, restore that file
from the original source and record its URL, version, license, and checksum.

The repeated cross-validation runner can instead use scikit-learn's packaged
copy of the Wisconsin Diagnostic dataset, avoiding an untracked CSV. This
fallback is the same named source dataset, but its identity against the
unavailable Kaggle CSV has not been checked. The pinned environment was tested
with Python 3.12.3:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python experiments/repeated_cv.py --repeats 10 --splits 5 \
  --output results/repeated_cv.json
```

To evaluate a supplied CSV in the notebook's schema:

```bash
python experiments/repeated_cv.py --csv data/data.csv \
  --repeats 10 --splits 5 --output results/repeated_cv.json
```

The runner reports out-of-fold sensitivity, specificity, precision, ROC-AUC,
PR-AUC, Brier score, top-label expected calibration error, and errors at
confidence thresholds 0.8 and 0.9. Scaling is fitted inside each training fold.
It reports per-repeat variation and stratified bootstrap intervals for the
first repeat's out-of-fold predictions; those intervals are conditional on
the fitted fold models and do not capture full training-procedure uncertainty.
There is no patient identifier in the packaged dataset, so these splits are
not patient-group-aware. This is an experimental evaluation, not independent
clinical validation.


### Evaluation integrity checks

The runner validates the CSV header and row widths before training and parses
the exact input bytes used for the SHA-256 receipt. It refuses contradictory
metadata fingerprints, nonfinite features, invalid fold settings and exact
duplicate feature vectors (including vectors with conflicting labels). It
checks train/test disjointness and one held-out prediction per row per repeat,
then writes strict JSON through an atomic replacement. Duplicate rejection
does **not** establish patient-level independence; distinct feature vectors
can still originate from the same patient. The evidence remains internal to
the named dataset and is not intended for clinical use.

Run the regression suite with the pinned environment:

```bash
python -m unittest discover -s tests -v
```
