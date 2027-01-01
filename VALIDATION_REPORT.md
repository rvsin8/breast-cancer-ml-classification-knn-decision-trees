# Internal research benchmark — 2026-12-31

**Research/education only. Not a medical device, diagnosis or triage tool.**
No external cohort, patient linkage, prospective study or device-level validation
was available. Reusing WDBC under a different download URL is not external
validation. All results below are internal and exploratory.

## Provenance and reproducibility

The packaged Wisconsin Diagnostic Breast Cancer data contain 569 records,
30 real-valued measurements and 212 malignant labels. Source attribution:
Wolberg, W., Mangasarian, O., Street, N., & Street, W. (1993), *Breast Cancer
Wisconsin (Diagnostic)*, UCI Machine Learning Repository,
https://doi.org/10.24432/C5DW2B. The source page reports CC BY 4.0 and describes
measurements of cell nuclei derived from fine-needle aspirate images:
https://archive.ics.uci.edu/dataset/17/breast-cancer-wisconsin-diagnostic.
The legacy Kaggle CSV is still absent; no equivalence or patient-disjointness
claim is made. Canonical packaged data SHA-256:
`b944e601f2291e48e880d1a25534eb22fabe5d13c359d2c2729e846398e567e4`.

The frozen report is [evidence/nested_validation.json](evidence/nested_validation.json),
SHA-256 `92dfa0e6a973d92dcdede393fa3ceac8f3137a19102e06f03e8b6d0e948a22b2`.
It contains aggregate results, fold model selections and thresholds, not
individual case records or serialized fitted models.

Run with Python 3.12 and the pinned requirements. The recorded run used Python
3.12.16, scikit-learn 1.8.0, NumPy 2.3.5 and SciPy 1.17.0.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m experiments.nested_validation --output results/nested_validation.json
```

## Protocol

Five outer stratified folds, five repeats. Four fixed baselines train in the
outer training partition: class prevalence, unpruned tree, scaled five-neighbor
KNN and scaled logistic regression. A separate nested procedure reserves 60%
of the outer training rows for a four-fold ROC-AUC hyperparameter search across
logistic, KNN, tree and SVC; 20% for logistic probability recalibration; and 20%
for choosing an empirical malignant sensitivity threshold. No outer test labels
enter any fitted model, calibrator or threshold selection. Every outer repeat
tests every record exactly once. The nested procedure uses fewer training rows
than the fixed baselines, so differences are not a pure calibration comparison.
Its raw selected-model scores are also recorded before recalibration.

Each repeat reports confusion counts, accuracy, discrimination, Brier score,
log loss, top-label ECE and selective risk. Repeats are not independent cohorts;
ranges describe split variability only. The paired bootstrap uses the same
first-repeat held-out rows for both models and resamples within class; it is
conditional on those fitted folds and not full training-procedure uncertainty.

## Main findings

Mean across five repeats (threshold 0.5, malignant positive):

| Procedure | Accuracy | Sensitivity | Specificity | ROC-AUC | PR-AUC | Brier |
|---|---:|---:|---:|---:|---:|---:|
| Prevalence | 62.74% | 0.00% | 100.00% | .4955 | .3703 | .2338 |
| Decision tree | 92.83% | 89.81% | 94.62% | .9222 | .8541 | .0717 |
| KNN | 96.63% | 92.55% | 99.05% | .9857 | .9800 | .0285 |
| Logistic regression | 97.75% | 95.85% | 98.88% | .9944 | .9932 | .0202 |
| Nested calibrated | 97.01% | 95.00% | 98.21% | .9917 | .9904 | .0252 |

The fixed logistic baseline outperformed the nested procedure on these mean
metrics; therefore the nested procedure is not claimed to be a superior model.
Relative to the selected model before calibration, mean Brier changed from
.0264 to .0252 and ECE from .0247 to .0158. Pooled OOF ranking can also change
because the calibrator varies by fold. The paired nested-versus-KNN first-repeat
conditional bootstrap interval for Brier improvement spans zero
(-.0040 to .0125). Sensitivity-difference interval is .0142 to .0755
(conditional, not a generalization guarantee).

**Threshold falsification:** a threshold targeting 95% sensitivity on its
separate development partition achieved only 93.58% mean outer sensitivity
and 96.75% mean specificity; three of five repeats fell below
95%. This is not a validated clinical threshold and must not be deployed.

**Abstention:** at confidence .9, the nested procedure retained 87.35% of all
records and 85.75% of malignant records on average. Its mean error among
accepted malignant records was 2.40%. Rejected cases are not counted as correct;
no clinical fallback workflow has been assessed.

**Synthetic stress:** adding Gaussian perturbations of 0.10, 0.25 and 0.50 times
outer-training feature SD gave mean accuracies 97.08%, 96.41%, 94.62%, and
sensitivities 95.19%, 94.25%, 92.64%, respectively. These perturbations need not
represent physically realizable FNA measurements, actual covariate shift, or
label-preserving clinical changes. They measure algorithmic sensitivity only.

## External validation gate (still open)

A genuinely independent, feature-compatible licensed cohort is required.
Before accessing its labels, register the fixed model/procedure, feature
mapping, endpoint, sites and patient-level disjointness, overlap checks,
missingness policy, sample-size justification, subgroup plan, uncertainty
method, frozen metrics and acceptance/failure tolerances. Report all deviations
and evaluate once without retuning. If the feature modality is incompatible,
that is a different model study. Clinical readiness additionally requires
appropriate clinical expertise, prospective evaluation and applicable approvals.

## Engineering verification

- Existing 16 tests plus six new tests passed locally (22 total).
- The full 25-fold run generated the archived aggregate results; a second
  complete run in the same environment reproduced the report byte-for-byte.
- A manually triggered GitHub Actions workflow is provided; no Actions run
  was initiated as part of this update.
- The original notebook and historical experiments are preserved.
