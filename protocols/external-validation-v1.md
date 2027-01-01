# Frozen external validation specification v1 (research only)

Target: untouched, licensed cohort with both benign and malignant breast mass
diagnoses and identical 30 FNA nuclear-image measurements, acquisition and
feature definitions reviewed before label access. Independent patients/sites
must be attested with documented linkage and source evidence; one record per
patient. Exact feature/ID checks are necessary but not sufficient.

Model: standardized logistic regression C=1, max_iter=3000, random_state=42.
Fit and threshold calibration: split the packaged WDBC data 60/40 stratified
with seed 42; fit scaler and model only on the 60% partition. Use the 40%
partition to select the rank tolerance threshold (target .95, confidence .95)
from malignant scores. No refit or threshold adjustment after external
results, and no target adaptation. Also assess fixed 0.5 threshold on that
same model. This specification is an exploratory follow-up to prior internal
results, not a retrospective claim of preregistration for those results.

Primary outcomes: external malignant sensitivity, specificity, exact
two-sided 95% binomial intervals. Secondary: accuracy, ROC-AUC, PR-AUC,
Brier score, log loss, accepted-class selective risk and site counts.
Report the fixed threshold and rank threshold, all denominators and misses.
The exploratory sensitivity criterion is observed sensitivity >= .95;
report whether its lower exact interval bound also reaches .95. Specificity
must be reported, not silently optimized. No clinical acceptance criterion
is established. Insufficient cases, incompatible schema, unreviewed cohort
or overlap -> not evaluable. The study does not confer clinical readiness.
