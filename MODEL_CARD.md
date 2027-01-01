# Model and data card

## Intended use

A teaching comparison of K-nearest neighbors and a decision tree on the Wisconsin Diagnostic Breast Cancer dataset. It is not a screening, diagnostic, treatment or clinical decision tool.

## Data provenance

The legacy notebook references an unavailable Kaggle CSV. The runner supports an explicit local CSV or scikit-learn’s packaged WDBC dataset (569 rows, 30 measured features; 357 benign, 212 malignant). The packaged source is the same named dataset, not proven byte-identical to the original CSV. No patient identifiers are included; patient-group disjointness is not established. Exact feature duplicates are refused.

## Evaluation

The legacy holdout confusion matrices were reproduced from the packaged dataset. A separate repeated stratified five-fold, ten-repeat run compares the fixed two models. Scaling is fit inside the training folds for KNN, and every row receives one held-out prediction per repeat. Mean accuracy in the archived run was 96.57% for KNN and 92.99% for the tree. Metrics include malignant sensitivity, specificity, ROC-AUC, PR-AUC and confidence/calibration diagnostics; the conditional first-repeat bootstrap intervals are not full procedure uncertainty.

## Limits

There is no independent cohort, clinical prevalence validation, device or demographic subgroup assessment, or prospective evaluation. The same finite dataset is reused across repeats; the repeated-fold results are not independent patient cohorts. Do not infer clinical suitability from accuracy or calibration.

## Reproduction

Use the pinned [requirements](requirements.txt) and `python -m unittest discover -s tests -v` from the repository root. The [runner](experiments/repeated_cv.py) has strict data, fold and output validation. The [README](README.md) documents the full experiment command; choose a fresh output path when preserving existing results. See [clinical validation limits](CLINICAL_VALIDATION.md).


## Extended benchmark

The December 31 nested protocol, calibration, threshold and synthetic-stress
experiments are documented in [VALIDATION_REPORT.md](VALIDATION_REPORT.md).
The new results are internal and row-wise, not independent validation. A
95% empirical sensitivity target did not transfer consistently to the outer
folds. No model or threshold is designated for clinical use.

## Source audit and conservative threshold

A pinned WDBC mirror matches all packaged features and labels in order and
has unique source identifiers. This is record-level identity, not verified
patient linkage. The WPBC cohort overlaps and has a different endpoint.
See [SUBMISSION.md](SUBMISSION.md) for internal threshold results and
independent evaluation boundaries.
