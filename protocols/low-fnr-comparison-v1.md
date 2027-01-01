# Low false-negative-rate model comparison (2027-01-01)

Exploratory WDBC development-cohort study, not clinical validation. This
protocol was specified before running this particular comparison, but the
cohort has already been studied repeatedly. No new independent evidence.

Primary endpoint: mean specificity of a fold-local model-selection procedure
versus fixed standard-scaled logistic regression at nominal 95% malignant
sensitivity with 95% rank-tolerance confidence. Also report empirical malignant
sensitivity, false negatives, positives, and all ten repeat-wise differences.
No statistical superiority claim from correlated repeats.

Use identical 10 × 5 stratified outer splits and 60/40 fit/calibration
partitions as threshold_validation.py (seed 42). Inside fit only, use fourfold
stratified CV and standardized partial ROC-AUC at 0.05 FPR with benign as the
positive class (so FPR is malignant false-negative rate). Candidates fixed:
logistic standard and log1p-scaled C={0.1,1,10}; RBF SVM C={1,10}, gamma=scale;
random forest 200 trees, min leaf 2 or 5; gradient boosting depth 2, 100 trees.
Deterministic candidate-order tie break. Fit winning model on fit partition,
then apply the existing conservative rank rule to malignant calibration scores.
Preserve same-split baseline. Candidate scores are ranking scores, not
calibrated probabilities. SVM decision function mapped via sigmoid solely to
fit existing [0,1] threshold interface. No refitting after calibration.

Also measure target sensitivity 97% and 99% with 95% confidence as prespecified
secondary endpoints. If rank zero is required, predict positive for all and
record infeasibility and specificity cost; never silently relax protection.
Report minimum malignant calibration size for a nontrivial rank-one threshold
at each target. No patient-level inference or new model selection using outer
outcomes; any future iteration needs fresh external data.

Reference: Tong, Feng and Li (2018), Neyman-Pearson classification algorithms
and NP receiver operating characteristics, Science Advances 4:eaao1659,
https://doi.org/10.1126/sciadv.aao1659. WDBC source:
https://doi.org/10.24432/C5DW2B (CC BY 4.0).
