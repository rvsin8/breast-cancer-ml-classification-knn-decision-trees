# Low false-negative-rate comparison, January 2027

**Negative primary result.** Fold-local model selection did not improve
specificity at the pre-specified conservative rank threshold. It reduced
observed missed malignancies but increased unnecessary positive decisions.
The fixed logistic model remains the baseline; neither model is clinically
validated.

The [protocol](protocols/low-fnr-comparison-v1.md) specifies the primary
endpoint before this run. Eleven candidate models (scaled and log-transformed
logistic, RBF SVM, random forest and gradient boosting) competed on partial
ROC-AUC inside a fitting-only fourfold selection procedure. Independent
within-fold threshold calibration and paired held-out cases were identical
to the previous fixed logistic evaluation.

| 95% target, nominal 95% tolerance confidence | Fixed logistic | Selected ranking model |
|---|---:|---:|
| Mean malignant sensitivity | 98.49% | 98.82% |
| Mean specificity (primary endpoint) | 69.55% | 66.27% |
| Repeats reaching observed sensitivity target | 10/10 | 10/10 |
| Nontrivial threshold folds | 50/50 | 50/50 |

The primary mean specificity difference was **−3.28 percentage points**;
the secondary sensitivity difference was **+0.33 points**. All ten paired
repeat-level differences are included in the evidence. Correlated repeats
re-evaluate the same 569 records and are not independent patient
observations. There is no claim of statistical superiority.

## Why a higher target needs more data

At nominal 95% rank-tolerance confidence, a nonzero rank requires at least
59, 99 and 299 independent exchangeable malignant calibration observations
for targets 95%, 97% and 99%, respectively. Each fold of this experiment
has only 68 malignant calibration records, so both stricter targets
yield rank zero in all 50 folds. That predicts everyone positive: 100%
sensitivity, **0% specificity**, not a useful classifier. Even the full WDBC
dataset contains only 212 malignant records. This sample-size requirement
is for threshold calibration under model/score and exchangeability
assumptions, not a sufficient clinical cohort size or guaranteed test result.

The data have been studied repeatedly; these are exploratory internal
results. No demographic/site covariates, independently verified reference
standard or external 30-feature cohort are available. See the separate
[new multicenter FNAC eligibility audit](FNAC_EXTERNAL_COHORT.md).

## Reproduce

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m experiments.low_fnr --output results/low_fnr.json
```

The complete [aggregate evidence](evidence/low_fnr.json) includes candidate
CV scores, fold role counts, threshold receipts and repeat-specific
sensitivity, specificity and error counts. It contains no individual patient
records. The original study and its results are unchanged. Research only.
