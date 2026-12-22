# When confidence cannot tell us which cases to review
**OncoLens • Phase 4 • Mathematical research note • 22 December 2026**

[Priority audit](LITERATURE.md) · [Single deadlines](verify.py) · [Joint deadlines](joint.py) · [Real-data calculation](profiles.py)

## Scope
A low score can be calibrated across a batch while providing no information about which particular predictions are wrong. We ask how much even immediate, perfect review can recover under a specific hidden-cluster assumption. The main result is a finite minimax theorem. The model is hypothetical. A separate empirical bound below needs no hidden-cluster assumption.

## 1. Game
There are m ≥ 2 visible groups, each containing n ≥ 1 distinct cases. All have been called negative. An adversary fixes one group and K distinct cases inside it (1 ≤ K ≤ n) as the only false negatives, before seeing the policy's private randomness. The policy can see group membership and case identifiers, with no restrictions on placements within a group. One unit of review reveals one previously unseen label exactly and immediately. No parallel delays, unequal costs, other label information or additional tests are modeled. Extend any policy to examine all cases. Let Tᵣ be the review number of its r-th false negative discovery.

For a confidence cutoff ε < 1/2, set all malignancy scores to K/(mn) ≤ ε. This is exact empirical calibration at the only score. Under uniform hidden group and uniform K-subset, even conditional on the visible group and identifier each case has the same prior probability. This construction is a hard subclass, not a claim that calibration implies clustering. For an unrestricted calibrated class containing these placements, the upper bound on guaranteed success still applies but attainability may fail.

## 2. Joint discovery-time theorem
Draw a uniform K-subset of 1,…,n with order statistics U₁,…,Uₖ and an independent uniform L in 1,…,m. Define

    Dᵣ = Uᵣ + (m−1)(U₁−1) + L−1.

For **every coordinatewise nonincreasing utility** f of the discovery-time vector, the maximum over randomized adaptive policies of the minimum expected f over placements equals E f(D). One policy attains all these values simultaneously, even without knowing K.

**Policy.** Independently permute groups and each group's cases uniformly. Cycle once through the groups in that order per round, revealing the next case from each. On the first positive, review the remainder of that group first. Any remaining reviews after exhaustion are immaterial.

### Proof
**Attainment.** At any fixed placement the active group's slot is uniform L and its positive positions are an independent uniform K-subset. First discovery takes m(U₁−1)+L reviews. Every later discovery takes Uᵣ−U₁ more. This gives the stated joint law, independent of placement.

**Upper bound.** Average uniformly over the m times binomial(n,K) placements. A policy's worst expected utility cannot exceed its average. It suffices to bound deterministic policies under this prior by conditioning on all private random bits.

After the first discovery, the only possible remaining positives are in the identified group. Conditional on the entire history the remaining positives are a uniform subset of the unseen cases there. The outcomes on successive visits to that group therefore have the same without-replacement law for every ordering, including adaptive orderings. Coupling by this outcome sequence shows that visiting only that group until exhaustion can only advance discoveries. We may fix this continuation.

Before the first discovery there is only one possible feedback string of each length, all negatives. Encode this path by a word with n copies of each group, extending arbitrarily past impossible histories. Number each occurrence within its own group starting at 1. In any group the positive positions along its local order are uniform. After the first hit we may use the same local order to finish that group.

**Exchange.** Suppose consecutive slots t,t+1 are occurrence a of group A followed by occurrence b of group B, with a>b. The groups differ. Swap the slots, keeping each local order intact. Only placements with first local positive at a in A or b in B are affected. Earlier hits lead to the same continuation. Later hits see the same tested cases after both slots.

For every affected A placement write the local positive positions as a+δ₁,…,a+δₖ with 0=δ₁<…<δₖ≤n−a. Pair it injectively with the B placement b+δ₁,…,b+δₖ, which fits because b<a. The two equally weighted placements have discovery vectors t+δ and t+1+δ before the swap, and the same two vectors exchanged afterwards. Their total utility is unchanged for **any** f. Each unpaired B placement moves every discovery one step earlier. There are no unpaired A placements. The average therefore cannot decrease.

Sorting all adjacent inversions yields rounds of first visits, then second visits, and so on. Ties have no effect by the same bijection. Thus a fixed cycle maximizes average utility under the uniform prior. Its average equals E f(D), proving the matching upper bound. ∎

This is a joint stochastic order under the uniform prior, and a simultaneous minimax statement for each utility. It does not assert that one policy beats every other policy at each individual placement.

## 3. Sharp consequences
- For any deadlines b₁,…,bₖ the optimal guaranteed probability of meeting all of them is P(Dᵣ ≤ bᵣ for every r). Unconstrained coordinates may use mn. This is stronger than optimizing marginal deadlines separately.
- At budget B the smallest worst-case expected number still missed is K minus the sum over r of P(Dᵣ ≤ B). Use expected number found as utility. When reviews must all be chosen before labels arrive, the corresponding value is K(1−B/(mn)) by uniform averaging and uniform sampling.
- The smallest budget guaranteeing r discoveries with certainty is m(n−K)+r+m−1. Indeed U₁ ≤ n−K+1 and Uᵣ ≤ n−K+r, with equality simultaneously for the final K positions and L=m. This event has positive probability. The theorem supplies necessity as well as sufficiency.
- The minimum worst-case mean time to discovery r is (r+m−1)(n+1)/(K+1) − (m−1)/2. The K+1 gaps of unmarked positions are exchangeable under a uniform subset, with mean (n−K)/(K+1). Substitute into Dᵣ and use utility −Tᵣ.
- For exact computation sum over U₁=j and Uᵣ=u. For r≥2 their multiplicity is C(u−j−1,r−2) C(n−u,K−r). For r=1 use u=j and C(n−j,K−1). Sum over L, keeping only successful triples, then divide by m C(n,K).

**Example.** Four groups of 25, four hidden false negatives, all scores 4%. With 20 immediate reviews the sharp guaranteed probability of finding at least one is 61.70%, of finding all four is 9.58%, and the optimal worst-case expected count remaining is 2.526. Without feedback 3.2 remain in expectation at optimum. Certainty of finding all four requires 91 reviews. If the cases can be anywhere across all 100, certainty needs 100. The single-group structure matters.

**A tighter concrete interpretation.** Restrict the possible placements to one group's K positives, with no prior indication of which group. The theorem remains valid for a policy supplied any fixed score vector or other fixed annotations independent of the placement, since the uniform-prior upper bound already permits arbitrary choices based on identifiers. If annotations restrict feasible placements, this argument must be revisited.

## 4. Separate empirical limit for identical profiles
Using the [Erlangen data](https://doi.org/10.24432/C53K6Z) and the Phase 3 eligibility rule, 831 complete cases have 424 distinct profiles of age, shape, margin and density. Of these, 63 profiles contain both labels across 264 records. A single deterministic label per profile must make at least **78 total errors** on this batch. This is the sum of minority counts. It is neither a population estimate nor a false-negative-only lower bound.

For a different game, give an oracle the class counts for each profile but hide assignments within profiles. Allow exactly B nonadaptive referrals, randomization and arbitrary binary calls on unreferred cases. Count both types of automatic error equally. Write w=min(benign,malignant)/size for each profile and repeat w once per record. The exact minimax expected residual error is the sum of the smallest N−B weights. Uniform assignment within each profile forces expected error at least w for each unreferred record. Conversely review the largest weights with random selection within profiles at ties and predict each remaining profile majority. Every placement has exactly that expected loss. No human review outcomes enter the metric.

| Referrals | 0 | 29 | 58 | 100 |
|---|---:|---:|---:|---:|
| Minimax expected residual total errors | 78 | 63.5 | 51.125 | 37 |

This empirical calculation does not verify the hidden-group model. The three Wisconsin examples had distinct feature profiles. Their persistence alone does not prove feature-level impossibility.

## 5. Reproduction
Run python verify.py, python joint.py and python profiles.py from this directory without optimization flags, using Python 3.10 or newer. No third-party dependencies. [Output](checks.txt) lists B, four discovery probabilities, expected discoveries and expected remaining, in that order. The full-action solver tries every unreviewed case at every reachable decision state, including after hits. Its uniform-prior maximum is an upper bound matched by the construction. The larger grouped recursion assumes optimal focus after the first hit. The separate joint solver tests all strictly increasing vectors of K deadlines for m=2,…,4 and mn≤8. All comparisons use integer counts or exact fractions. Overlapping checks are consistency tests, not statistical replications.
