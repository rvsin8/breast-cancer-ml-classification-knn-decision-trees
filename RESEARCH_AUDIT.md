# Research audit

## Scope and plain-English summary

This repository began as a small educational classification demo. Its notebook
loads a Wisconsin breast-tumor table, makes one random train/test split, fits a
default decision tree and a five-neighbor KNN, and compares their test
predictions. A reproducibility runner has now been added: it supports either
the missing original CSV or scikit-learn's packaged copy of the same named
Wisconsin Diagnostic dataset, then evaluates both models with repeated
stratified cross-validation. It is not a clinical decision system and has no
independent clinical validation.

The audit was performed on the clean starting revision `5f27d05` on branch
`research/adversarial-verification-audit`. The repository contained only
`README.md` and `notebooks/analysis.ipynb` (plus `.gitignore`). The notebook
reads `data/data.csv`, but that file is not tracked, ignored, or present in the
worktree.

## What exists and what is verified

| Area | Finding |
|---|---|
| Models | Notebook code fits `DecisionTreeClassifier(random_state=42)` and `KNeighborsClassifier(n_neighbors=5)`. |
| Dataset | README calls the input the Kaggle Breast Cancer Wisconsin Diagnostic dataset. No data, source URL, license, checksum, patient key, or data card is present. |
| Preprocessing | Drops `id` and `Unnamed: 32`, maps `M -> 1`, `B -> 0`, and scales KNN features using a `StandardScaler` fitted on training rows only. |
| Split | One row-wise 80/20 split with `random_state=42` and stratification. The saved output has 455 train and 114 test rows. Patient-level separation cannot be verified. |
| Model selection | No search or validation-based tuning is shown. The KNN value `k=5` and all tree settings are fixed in the notebook. |
| Class imbalance | The split is stratified; there is no class weighting, resampling, or threshold selection. Saved test support is 72 benign and 42 malignant. |
| Evaluation | The notebook saves hard-label confusion matrices only. The new runner computes out-of-fold score metrics and confidence-threshold errors; its summary is in `EXPERIMENT_LOG.md`. |
| Research claims | The saved notebook output is one split. The new repeated-CV results are exploratory resampling on the same WDBC source, not independent validation or clinical evidence. |
| Formal work | No manuscript, theorem, proof, Lean source, or certificate exists. Focused Python tests have now been added. |

The original notebook itself was not executed as a notebook because its
`data/data.csv` is missing and notebook dependencies are not declared. However,
the original 80/20 split and model pipeline were independently rerun against
scikit-learn's packaged WDBC copy; both confusion matrices exactly matched the
saved outputs. This verifies the result against that packaged copy, but the
missing Kaggle CSV's byte identity and provenance remain unverified. A
10-repeat, 5-fold run and the new unit tests were also completed in a temporary
environment (Python 3.12.3, scikit-learn 1.5.2, NumPy 2.5.5). The original CSV
is still absent; no independent cohort was used.

## Saved result arithmetic

The notebook's class convention is benign `0`, malignant `1`; rows and columns
of each matrix are actual and predicted labels, respectively:

| Model | TN | FP | FN | TP | Accuracy | Malignant precision | Malignant recall / sensitivity | Specificity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Decision tree | 68 | 4 | 4 | 38 | 106/114 = 92.98% | 38/42 = 90.48% | 38/42 = 90.48% | 68/72 = 94.44% |
| KNN | 71 | 1 | 4 | 38 | 109/114 = 95.61% | 38/39 = 97.44% | 38/42 = 90.48% | 71/72 = 98.61% |

The accuracy difference is exactly `109/114 - 106/114 = 3/114 = 1/38`,
approximately 2.63 percentage points. Both saved models miss four of the 42
malignant test rows. Thus the notebook supports a higher *observed accuracy*
for KNN on this split, but not a sensitivity improvement or a reliable clinical
advantage. The prediction identities are not saved, so a paired significance
test cannot be reconstructed.

Approximate 95% Wilson intervals calculated from those integer counts are:

| Quantity | Decision tree | KNN |
|---|---:|---:|
| Accuracy | 86.76%–96.40% | 90.14%–98.11% |
| Malignant sensitivity | 77.93%–96.23% | 77.93%–96.23% |
| Specificity | 86.57%–97.82% | 92.54%–99.75% |
| Malignant precision | 77.93%–96.23% | 86.82%–99.55% |

These are binomial intervals conditional on the saved test predictions and an
IID interpretation. They do not account for training-set variation, model
selection, clustering by patient, or distribution shift, and overlapping
intervals are not a test of the paired model difference.

## Reproduction and repeated cross-validation

The packaged data contains 569 records, 30 features, 212 malignant and 357
benign labels. Its canonical feature/label fingerprint is
`b944e601f2291e48e880d1a25534eb22fabe5d13c359d2c2729e846398e567e4`.
On this data, the original one-split code exactly reproduced tree
`[[68, 4], [4, 38]]` and KNN `[[71, 1], [4, 38]]`. This is a reproduction using
the package copy, not proof that the absent Kaggle file is identical.

The new runner completed 5-fold stratified CV repeated 10 times with
`random_state=42`. The scaler is fit independently inside every KNN training
fold. Hyperparameters remain fixed; there is no tuning, weighting, or
resampling. The table gives mean metrics across the 10 full out-of-fold
prediction sets; malignant is the positive class.

| Model | Accuracy | Malignant precision | Sensitivity | Specificity | ROC-AUC | PR-AUC | Brier | 10-bin top-label ECE | False-negative rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Decision tree | 92.99% | 90.50% | 90.71% | 94.34% | 0.9252 | 0.8556 | 0.0701 | 0.0701 | 9.29% |
| KNN | 96.57% | 98.11% | 92.59% | 98.94% | 0.9844 | 0.9777 | 0.0300 | 0.0220 | 7.41% |

The across-repeat standard deviation for sensitivity was 2.35 percentage
points for the tree and 0.45 points for KNN. These repeats reuse the same 569
records and are not independent cohorts. The runner also reports a
class-stratified bootstrap interval for the first repeat's OOF predictions.
Those are conditional-on-fitted-folds intervals; they do not capture training
procedure uncertainty:

| Metric | Decision tree 95% bootstrap interval | KNN 95% bootstrap interval |
|---|---:|---:|
| Accuracy | 88.75%–93.15% | 94.73%–97.72% |
| Malignant sensitivity | 81.60%–90.57% | 88.68%–95.75% |
| Specificity | 91.60%–96.36% | 97.48%–99.72% |
| Malignant precision | 85.71%–93.40% | 95.50%–99.49% |
| ROC-AUC | 0.8734–0.9247 | 0.9716–0.9935 |
| PR-AUC | 0.7789–0.8646 | 0.9641–0.9897 |
| Brier score | 0.0685–0.1125 | 0.0212–0.0400 |
| Top-label ECE | 0.0685–0.1125 | 0.0102–0.0348 |

For high-confidence errors, the tree assigned top-label confidence at least
0.9 to every OOF prediction in every repeat; its average selective risk was
7.01%, with 9.29% of malignant cases missed. KNN had mean coverage 95.52% at
confidence >=0.8, with 2.17% selective risk and 5.05% malignant false-negative
rate among all malignant cases. At confidence >=0.9, mean KNN coverage was
84.69%, selective risk 0.98%, and malignant false-negative rate 2.12%. These
are observed internal-CV results, not guarantees; confidence is not a safety
threshold.

## Leakage, confidence, and clinical limitations

The visible scaling step is correctly fitted on training data and then applied
to test data. Splitting occurs before the scaler fit. The target label is
encoded before splitting, but this only maps the two observed labels and does
not use feature information. No explicit feature selection or imputation is
shown. The original input file is missing, so its duplicate rows, missingness,
row-to-patient mapping, and target construction cannot be independently
checked. The CV run found no exact duplicate feature/label rows in the
packaged copy, but row-wise stratification is not a substitute for patient
grouping. The CSV `id` is dropped before splitting and is not documented as a
patient identifier.

The notebook still saves only hard predictions. The new runner computes
probability-based metrics and confidence-threshold risks from out-of-fold
predictions, but ECE is bin-dependent and the probabilities are not calibrated
by a separate calibration procedure.

Useful exact definitions for future work:

- Let `f(X)` be the predicted class, `q(X) = max_y p_hat(y | X)` the model's
  reported top-class confidence, and `C = 1{f(X) = Y}` the correctness
  indicator. The **confident-error event** at threshold `tau` is
  `{C = 0, q(X) >= tau}`.
- **Selective coverage** is `P(q(X) >= tau)` and **selective risk** is
  `P(f(X) != Y | q(X) >= tau)`, when the conditioning event has positive
  probability. These describe a score-and-threshold pair, not a guarantee.
- **Malignant false-negative rate** is `P(f(X) = 0 | Y = 1)`; its empirical
  estimate in the saved test set is `4/42`. The sensitivity estimate is its
  complement, `38/42`.
- A population is **calibrated** when `P(Y = 1 | p_hat(1 | X) = p) = p` for
  score values with positive probability (with an appropriate conditional
  version for continuous scores). Finite-bin expected calibration error is a
  chosen, bin-dependent estimator, not a universal property.

No subgroup attributes, acquisition metadata, independent test cohort,
prospective evaluation, or impact analysis is supplied. The repeated CV is
within the named development dataset; high accuracy must not be interpreted as
diagnostic readiness.

## Audit changelog

- Added the companion verification, Lean-status, clinical-validation,
  literature/novelty, experiment-log, and next-step records.
- Added pinned scientific Python requirements, an explicit CSV /
  packaged-dataset runner for repeated stratified cross-validation, focused
  unit tests, and README run instructions. The runner and tests have now been
  executed in a temporary environment.
- No source notebook, dataset, manuscript, proof, or model was modified.
