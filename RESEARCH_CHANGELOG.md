# Research changelog

- **Audit documentation:** Added `RESEARCH_AUDIT.md`,
  `THEOREM_VERIFICATION.md`, `LEAN_STATUS.md`, `CLINICAL_VALIDATION.md`,
  `NOVELTY_REVIEW.md`, `EXPERIMENT_LOG.md`, and `NEXT_STEPS.md`.
- **Evidence boundaries:** Recorded notebook methods and saved confusion
  matrices, independently checked their exact arithmetic, and reran the
  original holdout pipeline against the packaged WDBC copy with matching
  matrices.
- **Limitations:** Documented missing original CSV and its provenance,
  unpinned notebook environment, unavailable Lean toolchain, lack of
  independent clinical data, and failed external literature access. No source
  data, original notebook, proof, or manuscript was altered.
- **Reproducibility repair:** Added a pinned scikit-learn requirement,
  repeated-stratified-CV runner with optional source CSV and packaged WDBC
  fallback, calibration/error metrics, bootstrap intervals, focused tests, and
  usage docs. The runner and tests completed successfully in a temporary
  environment; the original CSV remains absent.


## 2026-12-31

- Added a nested, role-separated validation runner with fixed baselines,
  calibration, empirical threshold falsification, abstention and synthetic stress.
- Added six tests, pinned the locally tested scientific package versions,
  archived aggregate results, and added a manual-only quality workflow.
- Preserved original notebook and historical evidence; clinical use remains
  explicitly out of scope.

- Submission follow-up: source-mirror/overlap audit, rank-tolerance threshold
  comparison, full-refit OOB bootstrap and frozen external cohort evaluator;
  no clinical claims or fabricated external cohort.
