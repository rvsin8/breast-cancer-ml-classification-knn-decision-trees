# Novelty and literature review

## Priority assessment

The repository does not currently make a theorem-level contribution: it has
no theorem, manuscript, proof, or Lean source. Its KNN/tree comparison is a
standard application on a familiar diagnostic dataset. On the evidence
available, neither theoretical nor clinical novelty is established.

The information-limit identity in `THEOREM_VERIFICATION.md` is classical, not
novel. Applying it to a new feature representation or clinical cohort would
normally be a new application, not a new theorem. A genuinely new result would
need a precisely delimited assumption set and a comparison against classical
Bayes-risk, hypothesis-testing, selective-prediction, and group-risk results.

## Relevant prior work and exact overlap

1. **Selective classification / reject options.** El-Yaniv and Wiener,
   “On the Foundations of Noise-free Selective Classification,” *JMLR* 11
   (2010), 1605–1641, studies risk as a classifier abstains on selected
   examples. Geifman and El-Yaniv, “Selective Classification for Deep Neural
   Networks,” NeurIPS 30 (2017), develops a risk-controlling selective
   framework for neural classifiers. These works already make coverage-risk
   tradeoffs central. A future confidence-threshold plot alone would not be a
   novel method.
2. **Calibration.** Guo et al., “On Calibration of Modern Neural Networks,”
   ICML 2017, PMLR 70, 1321–1330, studies empirical calibration and
   temperature scaling. Calibration is distinct from accuracy and does not
   guarantee subgroup calibration or reliability under shift.
3. **Distribution shift.** Ovadia et al., “Can You Trust Your Model’s
   Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift,” NeurIPS
   32 (2019), evaluates uncertainty under shift and shows why in-distribution
   calibration does not settle shifted reliability.
4. **Conformal prediction.** Angelopoulos and Bates, “A Gentle Introduction to
   Conformal Prediction and Distribution-Free Uncertainty Quantification,”
   *Foundations and Trends in Machine Learning* 16(4) (2023), surveys
   marginal coverage guarantees under exchangeability. Such coverage is not a
   per-patient correctness guarantee, nor automatically a subgroup or
   distribution-shift guarantee.
5. **Groupwise risk-score incompatibilities.** Chouldechova, “Fair Prediction
   with Disparate Impact: A Study of Bias in Recidivism Prediction
   Instruments,” *Big Data* 5(2) (2017), 153–163, and Kleinberg,
   Mullainathan, and Raghavan, “Inherent Trade-Offs in the Fair Determination
   of Risk Scores” (2017), establish incompatibility results for particular
   calibration / error-balance conditions under unequal base rates and
   non-perfect prediction. These assumptions and conclusions must be stated
   exactly; neither is evidence of a universal medical-AI impossibility.
6. **Information bound.** The Bayes error identity in
   `THEOREM_VERIFICATION.md` follows classical binary hypothesis-testing
   mathematics (e.g. the total-variation characterization of optimal testing
   error in standard testing texts such as Lehmann and Romano, *Testing
   Statistical Hypotheses*, 3rd ed., 2005). It is not new to this repository.

Bibliographic pointers (not freshly fetched in this environment):

- JMLR: https://www.jmlr.org/papers/v11/el-yaniv10a.html
- PMLR: https://proceedings.mlr.press/v70/guo17a.html
- NeurIPS proceedings: https://papers.nips.cc/paper/2019
- Chouldechova DOI: https://doi.org/10.1089/big.2016.0047
- Kleinberg et al. preprint: https://arxiv.org/abs/1609.05807
- Conformal prediction survey DOI: https://doi.org/10.1561/2200000101

The environment could not resolve external hosts, so these references were not
independently opened or checked for current availability during the audit.
No priority claim is made beyond this preliminary comparison.

## Novelty bar for a next contribution

A useful direction is to test how confidence-threshold selective risk and
malignant false-negative risk change under a genuinely independent,
feature-compatible acquisition domain. This is scientifically motivated but
not novel by itself. A potential contribution would require a new, rigorous
bound or protocol with explicit assumptions, a finite counterexample search,
appropriate baselines, and externally sourced data. The current repository
cannot support that study because its data, scores, provenance, independent
cohort, and runtime dependencies are absent.
