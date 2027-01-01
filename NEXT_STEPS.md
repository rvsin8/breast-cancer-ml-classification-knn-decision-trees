# Next steps

## Highest-priority blockers

1. Restore and document the exact development CSV: source URL and version,
   license, checksum, data dictionary, label semantics, and whether rows are
   unique patients. The new runner's packaged-data fallback makes the protocol
   executable in an environment with its pinned dependency, but does not
   establish byte-for-byte identity with that missing CSV.
2. Run the exact CSV through the new runner and compare its canonical
   fingerprint with the packaged copy. Establish whether rows identify
   unique patients; if not, add group-aware folds rather than row-wise splits.
   The packaged-data 5x10 CV has been completed, but it does not prove
   patient-level separation.
3. Keep the runner's repeated-CV metrics as exploratory. For full
   training-procedure uncertainty, use a design that resamples/retrains the
   entire modeling pipeline or an untouched external test cohort; do not treat
   repeated folds as independent observations. Save only appropriately
   de-identified per-case outputs if needed for error analysis.
4. Obtain an independent, license-cleared, feature-compatible cohort before
   claiming external validation. Check overlap and patient/site separation.
   If only different feature modalities are available, treat the exercise as a
   separately trained model study, not validation of the current predictor.
5. Record a precise mathematical conjecture before formalization. Search
   counterexamples on small finite supports, state priors and group assumptions
   explicitly, and only then add Lean source/toolchain and prove the exact
   statement.

## Strongest feasible research question

**Question:** For a pre-specified classifier and an independent target
population, what is the malignant selective risk
`P(f(X) != Y | q(X) >= tau, Y=1)` as a function of threshold `tau`, and how
does it change between development and target domains?

**Falsification strategy:** Freeze the model, score definition, thresholds,
domain labels, subgroup definitions, and analysis before accessing target
labels. Report counts and confidence intervals at each threshold. A claim of
stable risk is falsified if target-domain estimates depart beyond the
pre-specified tolerance; insufficient denominator or missing compatible inputs
means “not estimable,” not success.

**Feasibility now:** The runner now supplies exploratory internal
cross-validated scores and confidence-threshold error summaries. The question's
independent-domain comparison is still not feasible: there is no compatible
external cohort, patient/domain metadata, or verified source CSV.

**Mathematical result attempted:** The classical total-variation Bayes error
identity is reconstructed in `THEOREM_VERIFICATION.md`. It is sharp and has an
exact two-point finite example, but is not novel. No stronger theorem is
claimed from the available evidence.

## Clinical boundary

Until independent, patient-level, site-aware validation and a prospective
clinical utility/safety study are completed, describe the repository only as an
educational machine-learning example. Do not frame either model as a diagnostic
decision system or recommend clinical use.


## December 31 engineering update

The nested model comparison, held-out calibration, separate threshold
selection, synthetic stress test, and conditional paired bootstrap have been
implemented and run. See [VALIDATION_REPORT.md](VALIDATION_REPORT.md).
The original source identity, independent patient/site-aware cohort,
full-procedure uncertainty and prospective clinical evaluation remain open.
