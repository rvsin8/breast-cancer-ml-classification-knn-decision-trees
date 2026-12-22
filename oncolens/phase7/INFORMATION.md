# The information price of finding hidden errors

## What is being measured?

Fix a finite review problem. A world x specifies all true labels. An action a is a deterministic adaptive review plan including all its branches. The binary payoff H(x,a) is one if the review goal is met. Use any nonempty finite world family, including unequal groups and unknown count vectors. Assume some plan succeeds for each world. Define the no-signal minimax success probability

    v = max over plan mixtures q of min over x of q{a : H(x,a)=1}.

A side channel observes x and sends a signal before reviews. The reviewer can select a plan using the signal and independent random coins. Any pre-shared randomness visible to the reviewer must be included in the signal when computing information. There is no further external help. The labels from the B ordinary reviews are not charged. The design metric is Shannon capacity, sup over input priors of mutual information in bits. It is a worst-prior statistical cost, not the number of bits in one message or a recommendation for an actual test. The signal is an ideal oracle allowed to see all hidden labels. A real diagnostic measurement can be more restrictive.

## Theorem A • One success target, arbitrary finite games

Among channels ensuring success probability at least α against every fixed world, the minimum capacity is exactly

    0                                        if α ≤ v
    α log₂(α/v)+(1−α) log₂((1−α)/(1−v))      if v < α ≤ 1.

Use continuity at endpoints. An impossible world makes any positive target impossible. For v=1 a constant signal suffices.

**Necessity.** Choose a least favorable prior μ by the finite minimax theorem. Every pure plan wins with μ-probability at most v. Under the actual joint law of world and selected plan the success probability p is at least α. Under the product of their marginal laws the corresponding probability s is at most v. Data processing twice, first to the selected plan and then to the success indicator, gives

    capacity ≥ Iμ(world;signal) ≥ Iμ(world;plan) ≥ d₂(p || s) ≥ d₂(α || v).

The last inequality follows from monotonicity when p ≥ α > v ≥ s. The mutual information bound applies under that specific least favorable prior. An arbitrary fixed prior need not have the same minimum.

**Attainment.** Let q attain v and let sₓ be its success probability at x. Use q unchanged if sₓ ≥ α. Otherwise draw a plan from q conditioned on success with probability α, and from q conditioned on failure with probability 1−α. Send the resulting plan as the signal. Its row distribution Qₓ has divergence from q equal to d₂(α || sₓ) ≤ d₂(α || v). For every input prior ν,

    Iν(X;A) = Σₓ ν(x) D₂(Qₓ || q) − D₂(Σₓ ν(x) Qₓ || q).

Nonnegativity of the last divergence gives the matching upper bound. This argument needs no single-cluster assumption. It is a finite minimax and information-radius specialization, with prior-art qualifications in PRIORITY.md.

## Theorem B • Several targets, one common channel

Return to the equal-size, one-active-group model with m groups, n cases per group and K positives in the affected group. All B test results are immediate and perfect. Complete the sequence after B if necessary. Let P be the law of the whole discovery vector D under the randomized cycling policy. In the notation of Phase 4,

    Dᵣ = Uᵣ + (m−1)(U₁−1) + L−1,

where U is a uniform ordered K-subset of 1 through n and L is an independent uniform slot from 1 through m. Use any finite collection of earlier-is-better functions gⱼ on discovery vectors and demand conditional means at least aⱼ in every world. The exact minimum channel capacity is

    min { D₂(Q || P) : Q supported on P and E_Q gⱼ ≥ aⱼ for every j }.

A single channel and a single review policy must meet all targets. The minimum over an empty set is infinity.

**Upper bound.** Let q be the base lottery over cyclic plans randomized by relabeling. At each world x multiply each plan's q-probability by Q(D(x,plan))/P(D(x,plan)). The denominator is positive on the original support. The base outcome law is P for each x, so every tilted row sums to one, has law Q and has divergence D₂(Q || P) from q. Apply the row identity from Theorem A.

**Lower bound.** Under the uniform prior the outcome law of any independent plan lottery is dominated by P for every earlier-is-better payoff, by the exchange proof in Phase 4. In particular this applies to 2 raised to the power λ·g, for any nonnegative vector λ. The divergence variational inequality applied to the actual joint law and the product of the marginal laws gives

    I(X;plan) ≥ λ·a − log₂ E_P 2^(λ·g).

Taking the supremum gives the displayed minimum. For clarity, in finite dimensions the function F(a) defined by that minimum is convex, proper, monotone and closed by compactness of the probability simplex on the support. Its conjugate is infinite if any λ is negative since a can decrease without limit. For nonnegative λ, optimizing first over a gives the log partition function by the Gibbs variational identity. Biconjugacy proves the result even when a boundary target requires diverging multipliers. No interior feasibility assumption is needed. This theorem uses the analytic joint-law proof. The entropy arguments are not Lean-certified.

## Theorem C • Fixed-length advice guaranteeing a first discovery

Suppose a noiseless message arrives before B ≥ 1 immediate tests. Require certainty on every admissible world. For any allowed family define τ as the minimum number of individuals intersecting every possible positive set. Then the exact number of messages is ceil(τ/B), and the minimum fixed word length is ceil(log₂ ceil(τ/B)).

Each message determines an all-negative path of at most B distinct queries. If their union misses some placement, no message can find a positive there. Randomization cannot improve certainty, since one can fix common random seeds for the finitely many states. Conversely split a minimum hitting set into blocks of size at most B and encode a block containing a positive. With one active group, τ=m(n−K+1) since every group must have fewer than K untouched cases. With arbitrary count family C, minimize Σ tᵢ over integer 0 ≤ tᵢ ≤ nᵢ subject to every k in C having some i with tᵢ>nᵢ−kᵢ. This exactly characterizes the hitting sets by their group sizes.

For other binary goals use the minimum number of deterministic plans whose success sets cover all placements. The same fixing argument proves exactness. The fractional covering number is 1/v by normalizing a fractional cover or scaling an optimal no-signal lottery by 1/v. Integral and fractional covers can differ. As n grows, this difference can be substantial. With one group, K=n/2, one review and n even, one bit of capacity suffices for certainty whereas a fixed word requires ceil(log₂(n/2+1)) bits. The oracle can randomize among many valid plans. This is not single-use compression to one physical bit.

## Numerical example • Four groups of 25, four errors in one group

With B=20, the baseline count of successful worlds for finding all four is 4,845 of 50,600. The distribution formula counts worlds via (first marked index j, slot l). The remaining b=min(n−j,B−m(j−1)−l) active-group tests must contain at least r−1 of K−1 remaining marks. Sum C(b,i) C(n−j−b,K−1−i) over i≥r−1, taking zero for b<0. Divide the total by m C(n,K).

| Goal at B=20 | No-signal probability | Minimum capacity for 95% | Minimum capacity for certainty |
|---|---:|---:|---:|
| At least one |0.616996|0.444665 bits|0.696667 bits|
| All four |0.095751|2.936204 bits|3.384569 bits|

First discovery with certainty requires 5 distinct messages, hence 3 fixed bits. For all four, at least 11 messages (4 bits) follow from the fractional bound. A simple 20-message (5-bit) scheme names the group and a clean block among five disjoint five-case blocks within it. Such a block exists because only four cases are positive. Review the remaining twenty. The precise integral optimum for that all-four example is not asserted.

**Two simultaneous targets.** Demand at least 95% probability of finding one and 75% probability of finding all four. Partition outcomes into all, some but not all, and none. The baseline vector is (969/10120,1055/2024,969/2530). The minimizing vector is (0.75,0.20,0.05). Its likelihood ratios relative to baseline strictly decrease from all to none. Thus its log likelihood is a constant plus nonnegative multiples of the two success indicators. The dual bound in Theorem B meets the primal cost of **1.803888 bits**. This exceeds the larger separate requirement, 1.763450 bits. The targets must be achieved by the same signal and review process.

**Clinical interpretation.** In the actual Phase 6 cohorts the single active group assumption was unreliable. Under only a known total of four among 100, uniform sampling instead gives probability C(20,4)/C(100,4) of finding all. Every deterministic adaptive tree has that same probability under a uniform prior if it tests exactly 20 distinct cases, because each next result is an ordinary draw without replacement conditional on the history. Randomly ordering all cases equalizes all placements. Theorem A therefore also gives an exact unclustered benchmark. This gives a baseline of 0.12356%, a 95% capacity threshold of 8.891255 bits and a certainty threshold of 9.660592 bits. Neither scenario is an estimate for a hospital. Calibration error, imperfect reference labels, test availability, cost, follow-up and patient outcomes have not been modeled.

## Extension • Joint targets without the single-group assumption

For unequal groups or a different feasible set, replace the common reference distribution P by a common lottery q on complete deterministic plans. Write Hⱼ(x,a) for target j's numerical reward. For world x let Rₓ be the probability vectors r on plans with Σₐ r(a)Hⱼ(x,a) ≥ aⱼ for each target. The exact cost is

    min over q  max over x  min over r in Rₓ  D₂(r || q).

Indeed, selecting the plan cannot increase information. Sending the plan directly achieves the same performance, so we can optimize over channels whose rows are the plan distributions. For fixed rows the capacity equals the minimum over centers q of the maximum row divergence. To see the reverse direction of this identity beyond the upper bound in A, choose a capacity-achieving prior and take its output marginal as the center. No row can have mass outside this support, since mixing in that row with weight ε would increase mutual information by a positive multiple of ε log(1/ε) plus O(ε). The derivative toward any point mass on x is then the row divergence minus capacity and must be nonpositive. This proves the identity. Minimize jointly over centers and rows. At a fixed center the rows have independent constraints, proving the formula. Empty feasibility sets have infinite cost.

This is a convex program with potentially enormous plan lists. For binary success it reduces immediately to A. Theorem B eliminates the plan lists in the clustered model. The small instance in projection.py tests that elimination. This extension uses the classical information-radius representation discussed in the audit.
