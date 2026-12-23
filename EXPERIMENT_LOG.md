# Experiment log

## Audit environment

- Repository starting revision: `5f27d05` (`main` before branch creation).
- Work branch: `research/adversarial-verification-audit`.
- Tracked experiment inputs: none. Notebook requests `data/data.csv`, which is
  absent from tracked, ignored, and present worktree files.
- Base environment: importing NumPy/scikit-learn failed; `jupyter`, `lean`,
  and `lake` were not found on `PATH`. The repository now pins the scientific
  Python runtime in `requirements.txt`; dependencies were installed into a
  temporary virtual environment outside the repository.
- Executed environment: Python 3.12.3, NumPy 2.5.5, SciPy 1.18.1,
  scikit-learn 1.5.2, joblib 1.6.0, threadpoolctl 3.8.0.
- Web-fetch attempts to `archive.ics.uci.edu`, `doi.org`, and `arxiv.org`
  failed at DNS resolution. Package-index access worked for installing pinned
  Python packages. No external dataset was downloaded.
- `jupyter`, `lean`, and `lake` remain unavailable. No advisory-database
  validation tool was exposed for the new dependency pins.
- Reproducibility repair: `experiments/repeated_cv.py` supports either the
  original CSV schema or scikit-learn's packaged WDBC copy. The original CSV
  remains absent; the package copy was used for the completed runs below.

## Existing experiment as recorded

The saved notebook code states:

1. Remove columns `id` and `Unnamed: 32`; map malignant to 1 and benign to 0.
2. Split rows with `test_size=0.2`, `random_state=42`, and
   `stratify=y_encoded`; saved shapes are 455 train and 114 test.
3. Fit a default decision tree with `random_state=42`.
4. Fit `StandardScaler` on `X_train` only; transform train and test separately;
   fit default KNN with `n_neighbors=5`.

Saved confusion matrices (actual rows, predicted columns):

```text
Decision tree:
[[68, 4],
 [ 4,38]]

KNN:
[[71, 1],
 [ 4,38]]
```

Those outputs imply class support of 72 benign and 42 malignant, accuracy
106/114 and 109/114, respectively. The original 80/20 split and both estimator
pipelines were rerun with scikit-learn's packaged WDBC copy; the confusion
matrices matched exactly:

```text
Decision tree: [[68, 4], [4, 38]]
KNN:           [[71, 1], [4, 38]]
```

This is an independent reproduction from the packaged copy, not byte-level
verification against the missing Kaggle CSV.

## Exact metric checks

Run the following standard-library-only arithmetic check from the repository
root. It checks the integer metric identities; it does not load data, train a
model, or certify notebook provenance.

```bash
python3 - <<'PY'
from fractions import Fraction

tree = {"TN": 68, "FP": 4, "FN": 4, "TP": 38}
knn  = {"TN": 71, "FP": 1, "FN": 4, "TP": 38}

for name, c in (("tree", tree), ("KNN", knn)):
    n = sum(c.values())
    accuracy = Fraction(c["TN"] + c["TP"], n)
    sensitivity = Fraction(c["TP"], c["TP"] + c["FN"])
    specificity = Fraction(c["TN"], c["TN"] + c["FP"])
    precision = Fraction(c["TP"], c["TP"] + c["FP"])
    print(name, "n", n, "accuracy", accuracy, float(accuracy))
    print("  malignant precision", precision, float(precision))
    print("  sensitivity", sensitivity, float(sensitivity))
    print("  specificity", specificity, float(specificity))

gap = Fraction(109, 114) - Fraction(106, 114)
assert gap == Fraction(1, 38)
assert tree["FN"] == knn["FN"] == 4
print("accuracy gap", gap, float(gap))
PY
```

Output:

```text
tree n 114 accuracy 53/57 0.9298245614035088
  malignant precision 19/21 0.9047619047619048
  sensitivity 19/21 0.9047619047619048
  specificity 17/18 0.9444444444444444
KNN n 114 accuracy 109/114 0.956140350877193
  malignant precision 38/39 0.9743589743589743
  sensitivity 19/21 0.9047619047619048
  specificity 71/72 0.9861111111111112
accuracy gap 1/38 0.02631578947368421
```

The following charts visualize only the notebook-recorded counts; they are not
a rerun or independent experiment:

```mermaid
xychart-beta
    title "Recorded test accuracy (single split; not rerun)"
    x-axis ["Decision tree", "KNN"]
    y-axis "Accuracy (%)" 0 --> 100
    bar [92.98, 95.61]
```

```mermaid
xychart-beta
    title "Recorded malignant sensitivity (single split; not rerun)"
    x-axis ["Decision tree", "KNN"]
    y-axis "Sensitivity (%)" 0 --> 100
    bar [90.48, 90.48]
```

Wilson 95% intervals in `RESEARCH_AUDIT.md` were computed from the recorded
integer numerators and denominators using `z=1.959963984540054`. They quantify
binomial sampling uncertainty only under an IID interpretation. They do not
include training variability or test-set selection.

## Completed repeated cross-validation

Command:

```bash
python experiments/repeated_cv.py --splits 5 --repeats 10 --bootstrap 1000 \
  --output results/repeated_cv.json
```

Dataset source was `sklearn.datasets.load_breast_cancer`, packaged with
scikit-learn 1.5.2: 569 rows, 30 features, 357 benign and 212 malignant. The
canonical features/labels SHA-256 fingerprint is
`b944e601f2291e48e880d1a25534eb22fabe5d13c359d2c2729e846398e567e4`. There
were zero exact duplicate feature/label rows. This is the same named WDBC
source, not an independent clinical cohort; no patient key is available.

Mean over the 10 complete out-of-fold repetitions; repeat SD is across the
10 repeated splits:

| Model | Accuracy (SD) | Malignant precision | Sensitivity (SD) | Specificity | ROC-AUC | PR-AUC | Brier | 10-bin top-label ECE | FNR (SD) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Decision tree | 92.99% (0.97 pp) | 90.50% | 90.71% (2.35 pp) | 94.34% | 0.9252 | 0.8556 | 0.0701 | 0.0701 | 9.29% (2.35 pp) |
| KNN | 96.57% (0.27 pp) | 98.11% | 92.59% (0.45 pp) | 98.94% | 0.9844 | 0.9777 | 0.0300 | 0.0220 | 7.41% (0.45 pp) |

95% percentile bootstrap intervals for the first repetition's out-of-fold
predictions:

| Metric | Decision tree | KNN |
|---|---:|---:|
| Accuracy | 88.75%–93.15% | 94.73%–97.72% |
| Malignant sensitivity | 81.60%–90.57% | 88.68%–95.75% |
| Specificity | 91.60%–96.36% | 97.48%–99.72% |
| Malignant precision | 85.71%–93.40% | 95.50%–99.49% |
| ROC-AUC | 0.8734–0.9247 | 0.9716–0.9935 |
| PR-AUC | 0.7789–0.8646 | 0.9641–0.9897 |
| Brier score | 0.0685–0.1125 | 0.0212–0.0400 |
| Top-label ECE | 0.0685–0.1125 | 0.0102–0.0348 |

These are 1,000 class-stratified row bootstrap replicates of one OOF
prediction set, conditional on its trained fold models. They do not include
training-procedure uncertainty, and repeated folds reuse the same 569 records.

Confidence-threshold results averaged across the 10 repetitions:

| Model | Threshold | Mean coverage | Mean selective risk | Mean malignant FN rate (denominator: all malignant records) |
|---|---:|---:|---:|---:|
| Decision tree | 0.8 | 100.00% | 7.01% | 9.29% |
| Decision tree | 0.9 | 100.00% | 7.01% | 9.29% |
| KNN | 0.8 | 95.52% | 2.17% | 5.05% |
| KNN | 0.9 | 84.69% | 0.98% | 2.12% |

The tree assigned confidence >=0.9 to every OOF prediction, including errors.
At threshold 0.9 the KNN reduced coverage; its observed selective error and
false-negative rates are not guarantees.

```mermaid
xychart-beta
    title "Mean OOF accuracy: 5-fold CV repeated 10 times"
    x-axis ["Decision tree", "KNN"]
    y-axis "Accuracy (%)" 0 --> 100
    bar [92.99, 96.57]
```

```mermaid
xychart-beta
    title "Mean OOF malignant sensitivity: 5-fold CV repeated 10 times"
    x-axis ["Decision tree", "KNN"]
    y-axis "Sensitivity (%)" 0 --> 100
    bar [90.71, 92.59]
```

The exact run output was written under `/tmp` and is not committed; rerunning
the command above writes an ignored `results/repeated_cv.json`.

## Requested analyses not reproducible from available artifacts

| Analysis | Status and precise blocker |
|---|---|
| Original notebook rerun | Blocked: missing `data/data.csv` and notebook environment is not pinned. |
| Original notebook rerun | The original cell sequence was reproduced with the packaged WDBC copy, but the notebook itself was not executed and the original CSV is absent. |
| Repeated cross-validation runner | Executed: 5 folds x 10 repeats, with 1,000 bootstrap replicates per model; reported above. |
| Patient leakage / duplicate handling | Unresolved: no patient key; exact source CSV unavailable. Packaged WDBC copy had zero exact duplicate feature/label rows, but folds remain row-wise and repeated records per patient cannot be ruled out. |
| ROC-AUC / PR-AUC | Not recoverable from old hard-label outputs; calculated from new out-of-fold scores and reported above. |
| Calibration / confident errors | Old notebook outputs lack scores; new runner calculated Brier, top-label ECE, selective risk, and thresholded FN rates on the packaged WDBC copy. |
| Subgroup analysis | Unavailable: no subgroup metadata or per-case predictions. |
| Shift analysis / independent validation | Blocked: no independent compatible dataset locally; external access failed. |
| Score/distribution charts | No case-level predictions or score-distribution chart are saved. The charts above visualize recorded notebook confusion-matrix rates and repeated-CV mean rates. |
| Lean build | Not applicable: no Lean project/source and no Lean toolchain. |

## Reproduction command when source artifacts are restored

Restore the exact licensed CSV at `data/data.csv` and record its URL, version,
license, checksum, and patient grouping/provenance. Install the pinned
dependencies in a documented environment, then execute
`notebooks/analysis.ipynb` from the repository root with a clean kernel
(for example, `jupyter nbconvert --to notebook --execute
notebooks/analysis.ipynb --output /tmp/analysis.executed.ipynb`). Compare the
new confusion matrices to the saved outputs before describing the old result as
reproduced. The standalone repeated-CV run is documented in `README.md`; its
packaged-data results must not be presented as a rerun of an unidentified CSV.
