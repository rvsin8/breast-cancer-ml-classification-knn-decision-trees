# Breast Cancer Wisconsin: exploratory classifier comparison

[Read the model and data card](MODEL_CARD.md) for intended use, split limitations and the validation boundary.

### Objective
Explore supervised machine learning for classifying breast tumors as benign or malignant. The notebook fits a Decision Tree and K-Nearest Neighbors (KNN), then reports accuracy, precision, recall, F1-score, and confusion matrices from one stratified train/test split. Its saved confusion matrices have been reproduced from scikit-learn's packaged copy of the same named dataset, but the missing Kaggle CSV's exact identity remains unverified. These results do not establish clinical usefulness.

### Dataset
Breast Cancer Wisconsin (Diagnostic) Dataset from Kaggle.

### Models Used
Decision Tree Classifier
K-Nearest Neighbors (KNN)

### Evaluation Metrics
Accuracy
Precision
Recall
F1-score
Confusion Matrix

### Key Findings
The notebook's saved one-split output records 95.61% KNN accuracy versus
92.98% for the tree; both have 90.48% malignant sensitivity. In a separate
5-fold, 10-repeat run on scikit-learn's packaged WDBC data, mean accuracy was
96.57% for KNN and 92.99% for the tree. These are exploratory internal results,
not independent validation. The tree is structurally easier to inspect;
interpretability and clinical utility have not been evaluated.

### Reproducible evaluation

The original notebook expects `data/data.csv`. To run it, restore that file
from the original source and record its URL, version, license, and checksum.

The repeated cross-validation runner can instead use scikit-learn's packaged
copy of the Wisconsin Diagnostic dataset, avoiding an untracked CSV. This
fallback is the same named source dataset, but its identity against the
unavailable Kaggle CSV has not been checked. The original archived experiment used Python 3.12.3; the current
dependency pins were verified locally with Python 3.12.16:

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


## Extended research benchmark (December 2026)

A new [nested validation report](VALIDATION_REPORT.md) compares prevalence,
tree, KNN and logistic baselines with independent within-fold calibration and
threshold selection, paired uncertainty and synthetic perturbations. See the
[aggregate results](evidence/nested_validation.json) for the full 25-fold
experiment. The fixed logistic baseline achieved 97.75% mean accuracy and
95.85% malignant sensitivity in this internal benchmark. This result does
not establish diagnostic performance in a new population.

```bash
python -m experiments.nested_validation --output results/nested_validation.json
```

The updated dependency file reflects the locally tested Python 3.12.16
scientific stack. Run the full unittest suite before changing the protocol.
The original notebook and historical audit remain for provenance.

## Submission follow-up

Read the [research submission](SUBMISSION.md) for the source identity and
overlap audit, conservative-threshold results, full-refit bootstrap and
frozen independent-cohort evaluation protocol. All 569 diagnostic records
match a pinned source mirror; the prognostic cohort overlaps and is rejected
as an external test. The rank-tolerance study reached 98.49% mean sensitivity
at 69.55% specificity internally, not a clinical validation claim.

## January 2027 low-false-negative benchmark

The [paired comparison](LOW_FNR_REPORT.md) tested 11 candidate ranking
models with separate conservative threshold calibration. The selected
procedure increased internal mean sensitivity to 98.82% but reduced
specificity from 69.55% to 66.27%; the primary endpoint did not improve.
A [multicenter FNAC data eligibility audit](FNAC_EXTERNAL_COHORT.md)
identifies an independent image cohort, not a compatible WDBC test set.
No clinical or state-of-the-art claim is made.
