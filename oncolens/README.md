# OncoLens | When three models miss the same malignancy

How often do models share errors, and which errors remain when borderline predictions go to review?

Run from this directory in a fresh Python 3.12 environment.

```sh
python -m pip install -r requirements.txt
python study.py
node check.js
```

Open OncoLens.html offline. Node is only needed for the optional dashboard logic checks. The original Kaggle notebook is unchanged.

## Internal results

[Wisconsin Diagnostic Breast Cancer](https://doi.org/10.24432/C5DW2B), via scikit-learn, contains 212 malignant and 357 benign breast mass samples, each represented by 30 measurements from digitized fine-needle aspirates. Adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These are cytology measurements, not screening mammograms.

| Model at 50% | Missed malignant | False alarms | ROC AUC | Brier score |
|---|---:|---:|---:|---:|
| Logistic regression |14|1|.9950|.0254|
| KNN |16|6|.9873|.0288|
| Decision tree |25|14|.9714|.0558|
| Average |17|3|.9933|.0298|

Each sample has one out-of-fold prediction per method. Five stratified outer folds use seed 42. Four inner folds fit standardized pipelines and sigmoid calibrators inside training data. The average equally weights the three scores. Malignancy is positive. No model tuning. These are descriptive results from one partition with no independent test cohort. Differences could vary across splits.

**Shared errors.** Rows 41, 74, 136, 206, 256, 264, 298 and 515 were malignant and fell below 50% on all three models. Agreement alone cannot rule out errors. These model scores share training data and inputs.

**Review simulation.** With average scores from 30% inclusive to 70% exclusive deferred, 39 cases await review. Of 20 malignant cases deferred, 11 would have been called benign and nine would have been correctly flagged. Six malignant cases still receive automatic benign calls. Review has unknown accuracy and cost. No patient benefit can be inferred.

## Pathologist collaboration brief

Could a cytopathologist identify a plausible reason for shared errors from the available measurements? Begin with a blinded review of the eight shared misses mixed with correctly classified malignant and benign controls. Record interpretations before revealing scores and labels. Document where original slides or additional clinical context would be necessary. Four displayed features are descriptive, not causal explanations. No clinician has reviewed this analysis.

## External validation plan

Before testing elsewhere, freeze the feature definitions, preprocessing, fitted models and thresholds. Seek an independent institution with comparable aspiration procedures, nuclear measurement methods, all 30 features and reference diagnoses for both classes. Verify governance, provenance and absence of overlap. A repackaged Wisconsin dataset is ineligible. Compare logistic regression with averaging at matched review budgets, report uncertainty intervals and audit residual misses. This dashboard does not accept patient data. No clinical or demographic generalization is established.

## Follow-up study

[Repeated errors, review workload and literature audit](AUDIT.md)
