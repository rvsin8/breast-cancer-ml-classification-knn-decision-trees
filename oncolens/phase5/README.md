# Phase 5 • How far does the discovery law extend?

[Original game](../phase4/README.md) · [Priority review](PRIORITY.md) · [Lean scope](FORMAL.md)

All results concern abstract finite games. A discovery is a reviewed hidden positive, or a confirmed true positive where stated. No fitted model, patient outcome or real review service is assumed.

## 1. Unequal sizes and several affected groups — exact certainty threshold

Let m groups have sorted sizes n₁ ≤ … ≤ nₘ. Exactly h groups are affected, each with exactly K hidden positives (1 ≤ K ≤ n₁). The rest have none. A placement is fixed before private randomness. Immediate perfect tests cost one each. For 1 ≤ r ≤ hK write c=m−h and q=ceil(r/K).

**Theorem.** The smallest number of tests guaranteeing r discoveries with probability one for every placement is

    B* = r + c + Σ_{i=1}^{c+q} (nᵢ − K).

**Upper bound.** Work in increasing size order. Within each group continue until all K positives are discovered, the global goal is met, or nᵢ−K+1 negatives certify inactivity. Once a positive appears at most nᵢ−K negatives can occur in that group. At most q active and c inactive groups are entered. The total negative cost is bounded by the displayed sum plus c. The r-th positive ends the search.

**Lower bound.** Against any deterministic policy, give the first nᵢ−K queries in each group negative answers. Call the next query in that group its crossing. Designate the first c distinct groups to cross as inactive, answering only negatives in them. All later crossing groups are active, with every crossing and subsequent query positive. An unfinished history is always completable by declaring enough uncrossed groups active and placing their K positives in untested positions. At r discoveries at least c+q crossings have occurred, incurring at least the c extra negatives and the smallest c+q base costs. For a deterministic policy this transcript defines a fixed consistent placement. For a randomized policy guaranteeing success with probability one, finitely many placements imply a common probability-one set of random seeds succeeding on all placements. Fixing one contradicts the deterministic lower bound below B*. This proof concerns certainty, not expected cost.

**Example.** Sizes 10,12,18,25 with h=2 and K=3 require exactly 35 tests to guarantee two discoveries, and 59 to guarantee four. Equal n and h=1 recover the original threshold.

## 2. Why a universal optimal policy can disappear

**Unequal sizes.** One affected group, sizes 2 and 3, K=2. Let p be the probability of starting in the smaller group. Worst-case first-test success is at most min(p,2(1−p)/3). Uniform within-group order attains this bound, uniquely requiring p=2/5 for optimality. Finding both in two tests has worst-case probability at most min(p,(1−p)/3), attained by staying after a hit. Its unique optimal p is 1/4. The upper bounds follow by averaging over placements within each group. Thus no one policy optimizes both deadlines.

**Several affected groups.** Even with equal sizes, two groups of three with one positive each disprove blind cycling for first discovery. Three successive tests in one group guarantee a discovery. Cycling after negatives tests two and one, missing both with probability (1/3)(2/3)=2/9 under uniform local orders. This disproves that specific rule, not every possible simultaneous optimum.

## 3. Imperfect tests — exact thinning law

Return to m equal groups of n, one affected with K positives. Every hidden positive is independently confirmed with probability s on its only test. Specificity is one and no retests are allowed. Only confirmed positives count. Draw all confirmation coins in advance. Let J be the number detectable. Conditional on J=j, the detectable set under the uniform prior is uniform over j-subsets in the active group. The remaining cases all return identical negative results.

Write Vⱼ(B,r) for the Phase 4 optimal guaranteed probability under j positives, zero if j<r. Then the exact minimax probability of confirming at least r by B is

    Σ_{j=r}^K C(K,j) s^j (1−s)^(K−j) Vⱼ(B,r).

Indeed, even giving j to the policy cannot exceed the prior-average sum by Phase 4. The same cycle-then-focus policy attains every summand without knowing j, because its local permutations randomize every fixed detectable set. This also holds for joint utilities by padding absent discoveries with time infinity. At full review, all K are confirmed with probability s^K. For s=0.9 and K=4 this is 65.61%.

**False positives change the problem.** Suppose two groups of two, one fully affected, sensitivity and false-positive probability both 1/2. Signals are independent fair coins unrelated to placement. Count true confirmations. In two reviews the probability of at least one true confirmation is 1/2 when testing once in each group. A random first group followed by staying after a positive signal and switching after a negative gives 1/4 + 1/8 = 3/8. The first term is success on the first test, the second is starting in the inactive group and switching to a confirmed positive. In fact 1/2 is optimal: average over the two possible groups, each test has unconditional true confirmation probability 1/4, and apply the union bound. Perfect specificity matters.

## 4. Delayed feedback — exact finite optimization

One affected group, equal sizes, perfect tests. A result from slot t is available before choice t+d+1. Count positives among B tested cases after pending results return. For a deadline on **returned** results instead, use max(0,B−d) actionable tests under this convention, counting a result at the end of slot t+d.

Let w be a length-B word of group choices with at most n occurrences per symbol. It describes the path with all available results negative. For occurrence j of group i at time t, let l=min(B,t+d) and a=min(n, number of i in the first l positions + B−l). With out-of-range binomial coefficients zero, define

    H(w) = Σ_{(i,j,t) in w} Σ_{u=r−1}^{K−1} C(a−j,u) C(n−a,K−1−u).

**Theorem.** The optimal worst-case probability of at least r discoveries is max_w H(w) / [m C(n,K)].

**Proof.** Under the uniform placement prior, the first positive tested in the active group is at some local position j. Until its result arrives the policy follows w, including pending choices. After that moment only the active group can yield more positives. Spending all possible remaining tests there maximizes discoveries. Conditional on the first hit, all subsequent unobserved positions are exchangeable, so one fixed local permutation suffices. Among positions j+1 through a, exactly u must be marked for the corresponding term, with K−1−u marks later. This counts each successful placement once. A deterministic policy therefore has average success at most the stated maximum. Randomly relabel the groups and independently permute their members before using a maximizing word. This makes its success probability equal to the same average against every fixed placement. ∎

**Counterexample.** m=n=K=r=B=2 and d=1. A cycle tests one per group and can never find both. Randomly choose one group and test both members for optimal probability 1/2. The exact formula is exponential by direct enumeration. It does not assert polynomial complexity or universal optimality.

## 5. Verification and limits

Use Python 3.11+ with assertions enabled. Run python groups.py, python noise.py and python delay.py. The full decision-tree solvers are separate from the formulas. See [counts](checks.txt). These are finite consistency checks. The extensions above have written proofs. No claim is made for arbitrary unequal positive counts, correlated errors, unrestricted retesting or a simultaneous closed form combining all four changes.

## 6. All four changes together

For arbitrary finite group sizes, specified possible per-group positive counts, independent binary test channels, fixed delay and a finite budget, there is also an exact matrix-game reduction. This reduction uses standard finite minimax theory. Assume a placement-independent channel conditional on group and true label, identical across members of each group. Do not allow retesting. Score the policy by a bounded utility depending only on the tested groups, labels and signals, such as obtaining two true confirmations.

Index columns by feasible vectors of positive counts. Index rows by deterministic group-choice policies using only available signals and their own past actions. Evaluate entry A by drawing without replacement within groups, multiplying the binary signal probabilities, and summing terminal utility over histories. With x a probability vector over rows the value is

    max_x min_column (xᵀ A)_column.

For any fixed column, average uniformly over compatible placements. Case identities convey no further information under this prior. Every policy with private randomness reduces to a distribution over deterministic group policies by fixing its coins and tracking the chosen identities internally. This bounds its worst case from above. Conversely independently permuting the members of each group realizes each matrix entry against every fixed placement in that column. Thus mixing the rows attains the bound. The dual is a distribution on columns minimizing the maximum row payoff. This is a finite algorithm, potentially very large.

**Exact example.** Sizes (2,3,4), two affected groups of two positives each, sensitivity 3/4, false-positive rate 1/8, three reviews, one further review before feedback. The objective is at least two true confirmations among the three tested cases after results return. Group indices start at zero.

| Policy class | Feasible pure policies | Optimal guaranteed probability |
|---|---:|---:|
| Batch | 26 | 5/16 = 31.250% |
| Delayed adaptive | 76 | 459/1328 ≈ 34.563% |

For the adaptive policy, with probability 35/83 make all three reviews in group 1. Otherwise start in group 2, then group 0, then choose group 0 if the first signal was negative or group 1 if positive. Uniformly permute cases in each group. The matching upper certificate puts probabilities (0,32/83,51/83) on active pairs (0,1), (0,2), (1,2), respectively. Run python combined.py. SciPy proposes a support and weights. Exact fractions verify feasibility and identical lower and upper values against every column and every row. This is a synthetic illustration, with no implied clinical effect.
