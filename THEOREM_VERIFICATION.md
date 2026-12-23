# Theorem verification

## Repository theorem inventory

There are no theorem statements, mathematical manuscripts, proof scripts, or
experimental certificates in the repository. In particular, there is no
repository-specific impossibility or incompatibility theorem to reconstruct or
claim as verified. The README's model-performance statements are empirical
claims, not theorems.

## Strongest quantitative claim: saved KNN accuracy exceeds saved tree accuracy

**Exact claim evidenced by the notebook output:** On one stratified test split
of 114 rows, KNN has 109 correct hard predictions and the decision tree has
106. Therefore KNN's observed accuracy exceeds the tree's by `3/114 = 1/38`.

**Assumptions and limits:** This is arithmetic conditional on the saved
confusion matrices being faithfully produced from the stated split and the
same test records. It does not assert a population performance ordering,
statistical significance, generalization to other patients or sites, or
clinical utility. The source data, row identities, and paired prediction
vectors are unavailable, so those assumptions cannot be independently checked.

**Reconstruction:** For a confusion matrix `[[TN, FP], [FN, TP]]`, accuracy is
`(TN + TP) / n`. The notebook gives tree `TN=68, FP=4, FN=4, TP=38`, and KNN
`TN=71, FP=1, FN=4, TP=38`. Thus the counts correct are `68+38=106` and
`71+38=109`, both with `n=114`. Subtracting gives `(109-106)/114 = 3/114 =
1/38`. The arithmetic is independently checked in `EXPERIMENT_LOG.md`.

**Falsification / sharpness:** The claim is false if any saved matrix entry or
test denominator is wrong. It is sharp as a statement about these counts: the
observed gap is exactly three test cases, and no tighter value follows from
rounded percentages. A new random split or external cohort could reverse the
ordering without contradicting this finite-sample statement. No paired
comparison can be calculated from aggregate matrices alone.

## Established information-limit result relevant to this project

This is a classical Bayes-classification identity, included as an independently
checked mathematical lens, **not** as a theorem found in this repository or a
novel contribution.

Let `Y` be binary with equal priors, and let `P_0` and `P_1` be the
class-conditional probability measures of the *observed representation* `Z`.
For every measurable classifier `h`,

`P(h(Z) != Y) >= (1 - TV(P_0, P_1)) / 2`,

and the Bayes-optimal error equals that lower bound. Equivalently, optimal
accuracy is `(1 + TV(P_0, P_1))/2`. Here
`TV(P_0,P_1) = sup_A |P_0(A)-P_1(A)|`; if the measures have densities `p_0,p_1`
with respect to a common measure, `TV = (1/2) integral |p_0-p_1|`.

**Assumptions:** Binary labels, equal class priors, a common measurable
observation space, and unrestricted measurable classifiers over the observed
representation. This is a population statement, not an empirical confidence
interval and not a bound for one trained model absent a data-generating
distribution.

**Proof reconstruction:** For a classifier that predicts class 1 on measurable
set `A`, its error is
`(P_0(A) + P_1(A^c))/2 = (1 - (P_1(A)-P_0(A)))/2`.
The supremum of `P_1(A)-P_0(A)` over `A` is `TV(P_0,P_1)`, attained by a
likelihood-ratio region (up to ties); minimizing the error therefore gives
`(1-TV)/2`. Any other `A` has no larger difference and hence no lower error.
This proves both the bound and its attainability.

**Finite exact check:** Let `Z` take values `{a,b}` with
`P_0(a)=3/4`, `P_0(b)=1/4`, `P_1(a)=1/4`, and `P_1(b)=3/4`, and let the priors
be equal. Then `TV = (|3/4-1/4|+|1/4-3/4|)/2 = 1/2`; minimum error is `1/4`
and maximum accuracy is `3/4`. The likelihood rule predicts 0 at `a`, 1 at
`b`, and attains those values exactly. This also shows that irreducible
overlap remains even for the optimal classifier. Calling a score “confidence
1” cannot remove this error; that score would simply be miscalibrated.

**Unequal priors:** If `P(Y=1)=pi` and `P(Y=0)=1-pi`, with densities `p_0,p_1`,
the Bayes error is
`integral min((1-pi)*p_0(z), pi*p_1(z)) dz`. The equal-prior expression must not
be silently applied to imbalanced populations. The notebook's 72/42 test
composition is not evidence that the underlying population has equal priors.

**Groups:** If group `G=g` is observed and each group has equal within-group
class priors, the bound applies separately using
`TV(P_0(.|g), P_1(.|g))`. With unequal within-group priors use the weighted
integral above. A pooled bound is not a groupwise guarantee; if group is not
observed by the classifier, the relevant class-conditionals are mixtures and
the classifier cannot in general attain each group's separate Bayes rule.
Nothing in this repository supplies group labels with which to test such
claims.

**Novelty and correspondence:** This result is standard binary hypothesis
testing / Bayes-risk mathematics (see the references in `NOVELTY_REVIEW.md`).
No Lean formalization exists here, and no correspondence claim with a Lean
proof is made.
