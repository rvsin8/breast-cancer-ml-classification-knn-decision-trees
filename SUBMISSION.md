# Breast cancer classification — research submission

**Status:** completed reproducible internal benchmark; independent clinical
validation not established. Research/education only, not a clinical tool.

## Abstract

This project compares traditional classifiers for the Wisconsin Diagnostic Breast
Cancer (WDBC) dataset and examines model confidence, sensitivity/specificity
tradeoffs and reproducibility. A 5-by-5 repeated internal evaluation found that
fixed standardized logistic regression had 97.75% mean accuracy, 95.85%
malignant sensitivity, 98.88% specificity and ROC-AUC 0.9944. A separate
10-by-5 internal evaluation of a rank-based threshold reached 98.49% mean
sensitivity at 69.55% mean specificity; the observed 95% sensitivity target
was reached in all ten repeats. This setting is exploratory and does not
establish clinical safety or independent generalization.

## Source identity and overlap audit

The WDBC and prognostic WPBC source files were retrieved from a pinned public
mirror, not directly from UCI. The mirror's diagnostic feature and label
arrays match scikit-learn's packaged WDBC dataset exactly, in order.
569 records have 569 distinct source identifiers, and the existing row-wise
folds therefore separate those identifier values. This does not prove that
IDs represent unique people, that no patients recur under different IDs, or
that multiple sites were represented. No identifier values or individual
patient rows are committed here.

The prognostic WPBC cohort is **not** a valid independent diagnostic test:
156 of its 198 records have exactly matching 30-feature vectors in WDBC
(all 156 corresponding diagnostic cases are malignant), and 139 source
identifier values overlap. Its outcome is recurrence, not benign/malignant
diagnosis. The other public dataset leads documented below differ in feature
modalities or endpoint. No candidate was certified as an independent
compatible cohort during this submission.

Sources:

- WDBC, Wolberg et al., UCI Machine Learning Repository,
  https://doi.org/10.24432/C5DW2B
- WPBC: https://archive.ics.uci.edu/dataset/16/breast+cancer+wisconsin+prognostic
- Coimbra (blood/anthropometric predictors):
  https://archive.ics.uci.edu/dataset/451/breast+cancer+coimbra
- Wisconsin Original (nine cytology attributes):
  https://archive.ics.uci.edu/dataset/15/breast+cancer+wisconsin+original
- Retrieved diagnostic/prognostic bytes (pinned mirror):
  https://github.com/linyi0604/MachineLearning/tree/9273f7938fc2ac09394b49bf82682aab5aa09b53/data/breast

Receipts and aggregate findings: [source audit](evidence/source_audit.json).
The absent legacy Kaggle CSV's byte identity remains unresolved.

## Threshold falsification and improvement

Fixed standardized logistic regression uses 60% of each outer training
fold for fitting and 40% for threshold calibration. All three threshold
rules use the same fitted model and untouched outer-fold observations.

| Threshold | Mean malignant sensitivity | Mean specificity | Repeats meeting observed 95% sensitivity |
|---|---:|---:|---:|
| 0.5 | 95.42% | 98.85% | 6/10 |
| Empirical 95% | 93.68% | 98.63% | 1/10 |
| Conservative rank tolerance | 98.49% | 69.55% | 10/10 |

For the conservative rule, choose the largest rank k such that the upper-tail
probability of Binomial(n, 0.05) at k is at least 0.95. The threshold is the kth
smallest calibration malignant score (ties are accepted); if no positive rank
qualifies, the rule predicts everyone positive. The tolerance statement
requires a fixed fitted predictor and independent exchangeable calibration
and future malignant scores; these assumptions are not established for
clinical populations. The new result is internal and exploratory, because the
follow-up was motivated by previous internal results. Its increased sensitivity
comes with a large false-positive tradeoff; it is not a recommended threshold.

A separate 200-replicate stratified bootstrap refits the fixed logistic
pipeline from scratch on in-bag data and scores disjoint out-of-bag records.
The median OOB accuracy is 97.34%; median sensitivity 94.97%, with a descriptive
2.5–97.5 percentile range of 89.15–98.78%. This incorporates estimator refitting
but is a variability summary, not a calibrated population confidence interval.

Full aggregate evidence: [threshold run](evidence/threshold_validation.json).
Earlier benchmark and calibration/stress results: [validation report](VALIDATION_REPORT.md).

## Independent evaluation readiness

[External validation protocol](protocols/external-validation-v1.md) defines
the fixed model, threshold rule and outcomes. The external evaluator fails
closed on missing provenance review attestations, incompatible feature schema,
duplicate patient identifiers, missing site identifiers, exact feature overlap,
source ID overlap, or a mismatched frozen protocol digest. It reports
aggregate counts and exact binomial intervals when a genuinely eligible cohort
is supplied; attestation truth and patient/site disjointness require external
verification. It has been tested only with synthetic unit-test fixtures, not
a clinical cohort. No synthetic result is presented as independent evidence.

Protocol SHA-256: 39b51300daa6a45a25ed89ff58245fbcafdae0a55f1ec3a9bde57fb2b02198eb

## Reproduction

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m experiments.nested_validation --output results/nested_validation.json
python -m experiments.threshold_validation --output results/threshold_validation.json
python -m experiments.source_audit /path/to/wdbc.data /path/to/wpbc.data --output results/source_audit.json
```

Source files should be obtained from UCI or checked against the pinned mirror
receipts (do not publish individual rows or IDs). For a governed external
study, use the evaluator with the reviewed manifest and target CSV as defined
by `experiments/external_gate.py`; use a new output path.

## Conclusion

The completed research deliverable distinguishes model discrimination from
threshold performance, records negative overlap evidence, preserves historical
results, and supplies a reproducible validation pipeline. External data,
clinical expertise and prospective study are still required for clinical
claims. GitHub Actions remains manual-only to avoid unapproved consumption.
