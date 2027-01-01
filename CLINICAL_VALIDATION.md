# Clinical and independent-dataset validation

## Outcome

No independent clinical dataset was downloaded or evaluated in this audit.
The development CSV itself is absent. A repeated-CV experiment was run using
scikit-learn's packaged copy of the named Wisconsin Diagnostic dataset, which
is the same development source rather than an independent cohort. No patient
data, labels, or outcomes were fabricated.

The saved 114-row result is a single internal random holdout from the same
dataset described by the README, not independent validation. Its exact
confusion matrices were reproduced from scikit-learn's packaged WDBC data.
On 5-fold CV repeated 10 times with the packaged data, mean malignant
sensitivity was 90.71% for the tree and 92.59% for KNN; mean false-negative
rates were 9.29% and 7.41%. The 95% bootstrap intervals for sensitivity on the
first repeat's out-of-fold predictions were 81.60%–90.57% for the tree and
88.68%–95.75% for KNN. These intervals are conditional on fitted fold models
and do not capture training-procedure uncertainty.

The CV runner observed mean KNN selective risk of 2.17% at confidence >=0.8
(95.52% coverage), and 0.98% at confidence >=0.9 (84.69% coverage). The
corresponding malignant false-negative rates, using all malignant cases as the
denominator, were 5.05% and 2.12%. The decision tree assigned confidence >=0.9
to all cases and had 7.01% mean selective risk and 9.29% malignant
false-negative rate. These are exploratory in-source estimates, not safety
guarantees. Patient-level separation and clinical workflow validity remain
unestablished.

## Dataset suitability

The source is described only as the Kaggle Breast Cancer Wisconsin Diagnostic
dataset; no Kaggle URL, version, license, checksum, or original patient/source
provenance is recorded. A second copy or repackaging of this same dataset would
not constitute independent validation.

Potential discovery leads are not cleared or used datasets:

| Candidate | Why it is not evidence in this audit |
|---|---|
| UCI Breast Cancer Wisconsin (Diagnostic) | This is the named source cohort / same diagnostic data, so it is development data, not an independent cohort. |
| UCI Breast Cancer Coimbra | A separate small cohort with different clinical variables and a different prediction setup; its feature schema does not match the notebook's 30 image-derived nuclear measurements. It cannot directly test this fitted model. The official page/license was not reachable for verification during this run. |
| Breast Cancer Wisconsin (Original) | Different cohort and nine cytology attributes, not the notebook's 30 features. It could support a separately trained external-domain study only after endpoint, feature, and license/provenance checks; it is not a direct holdout for this model. |

Before any candidate is used, confirm its current license and permitted use from
the source, data dictionary, label definition, dates/sites, patient-level
identifiers or grouping information, missingness, and overlap with development
records. A similarly named dataset is not automatically independent or
clinically comparable.

## What the repository does and does not show

- The notebook test set has 42 malignant cases, with 4 false negatives for
  both models. It does not preserve case identifiers, confidence scores, or
  enough information to inspect those cases.
- No demographic, site, scanner, pathology, treatment, or acquisition
  covariates are available for subgroup or shift analyses.
- The old notebook saves no probabilities. The new runner calculates
  score-based metrics, but no calibrated probability outputs or per-case
  predictions are committed. Calibration drift cannot be estimated without an
  independent cohort.
- The new runner reports ROC-AUC and PR-AUC from out-of-fold scores on the
  packaged dataset; the notebook's old output has only hard labels.
- No evidence supports a treatment recommendation, triage threshold, benefit
  to patients, or clinical deployment.

**Conclusion:** These models are experimental classroom examples, not validated
clinical decision systems. No independent clinical performance claim is made.


## Submission follow-up

See [SUBMISSION.md](SUBMISSION.md) for the exact source-mirror match of all
569 diagnostic records, 156 feature overlaps with the prognostic cohort,
the conservative threshold tradeoff and the independent-cohort eligibility
and evaluation code. Patient identity across sites, independent performance
and clinical utility are still not established.
