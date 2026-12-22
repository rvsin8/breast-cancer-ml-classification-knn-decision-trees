# When does one search strategy optimize all deadlines?

Consider perfect immediate individual tests without replacement. Exactly K ≥ 1 positives occur in one unknown group. Discard groups of size less than K, which cannot contain any positive and give no useful feedback. Let nᵢ be the remaining sizes, N their sum, Cᵢ = binom(nᵢ,K) and S = Σ Cᵢ. There is at least one feasible group. A placement is fixed before randomization. No signal is available.

**Theorem.** A single randomized review policy is minimax for every earlier-is-better discovery reward if and only if K = 1 or all feasible groups have the same size. In fact two deadlines suffice to expose every exception. Let α be a required worst-case chance of finding a positive on query one, and β the analogous chance of finding all K by query K. The exact feasible region for these two marginal guarantees is

    α, β ≥ 0,       Σᵢ max(α nᵢ/K, β Cᵢ) ≤ 1.

**Necessity.** Let pᵢ be the probability that the first query belongs to group i. Averaging the first-hit probability over the uniform K-subsets in i gives pᵢ K/nᵢ, so pᵢ ≥ α nᵢ/K. Fix the reviewer's entire random tape. Finding K by K requires the all-positive branch, which specifies one K-set. Therefore at most one placement in i wins, and none can win unless the first query lies there. Averaging over tapes and summing over the Cᵢ placements yields pᵢ ≥ β Cᵢ. Sum both requirements using the larger within each group.

**Sufficiency.** Allocate to each group its larger requirement and distribute any leftover probability arbitrarily. Sample that group and review a uniform random ordering of it first. Against each placement in i the first and completion probabilities are exactly pᵢ K/nᵢ and pᵢ/Cᵢ. This also proves that adaptation cannot improve this particular tradeoff.

**Classification.** The separate maxima are K/N and 1/S. Attaining both forces the two probability vectors (nᵢ/N) and (Cᵢ/S) to coincide since each sums to one. For K ≥ 2 the ratio Cᵢ/nᵢ = binom(nᵢ−1,K−1)/K is strictly increasing in nᵢ. This proves necessity. For K = 1 a random permutation is optimal for every deadline by averaging over the uniformly placed single positive, and hence for every monotone reward by summing level sets. Equal feasible sizes are covered by the joint law in FORMAL.md. This proves both directions.

**Frontier.** Sort sizes increasingly. For 0 ≤ α ≤ K/N the largest β equals

    min over r=0,…,m−1 of (1 − α Σ_{i≤r} nᵢ/K) / Σ_{i>r} Cᵢ,

where indices begin at 1. The groups where the first term inside the maximum wins form a prefix because Cᵢ/nᵢ is nondecreasing. Thus the sum of maxima is the maximum over prefix splits. The all-first split supplies the constraint on α.

**Example.** Sizes 2 and 3, K = 2. Maximizing first discovery gives 40% and caps completion at 20%. Maximizing completion gives 25% and caps first discovery at 37.5%. Demanding both maxima requires group probabilities summing to at least 1.15. The obstruction is a conflict in how to spend the first query.

**Implication for information.** A fixed baseline distribution P cannot give the exact minimum channel capacity via a single KL projection for every list of marginal deadlines in an unequal feasible instance with K ≥ 2. Otherwise, setting each constraint in isolation would identify the two P marginals with their separate zero-cost maxima. P itself would then certify zero cost for both together, contradicting the theorem. The zero-cost claim is exact by compactness after replacing messages by a finite set of contingent plans. Capacity zero forces identical rows. This does not rule out an optimization over a family of baseline distributions.

[Independent tests](boundary.py) enumerate designated first cases and K-sets, including mixed-group sets. They optimize probabilities over the resulting success vectors without using the group-level constraint. All 625 checks agree with the frontier. These tests supplement the written proof. This classification has not been formalized in Lean. Priority is open.

## Exact information price of incompatibility

Keep the two deadlines and permit an ideal signal as in Phase 7. For a candidate center allocating pᵢ to group i, define a three-cell distribution in the order completion, first only, neither.

    Pᵢ = (pᵢ/Cᵢ, pᵢ K/nᵢ − pᵢ/Cᵢ, 1 − pᵢ K/nᵢ).

The exact cost is the minimum over group probability vectors p of the largest, over i, of

    min { D₂(Q || Pᵢ) : Q₁ ≥ β, Q₁ + Q₂ ≥ α }.

**Proof.** Convert each deterministic plan to its first K queries on the all-positive branch. An early stop can be extended. If these queries leave the first group, replace them with a K-tuple in that group keeping the first query. The first event is unchanged and completion could only improve since it was impossible on the original mixed branch. All queries can therefore be taken in one group without increasing signal information. Use the [information-radius characterization](../phase7/INFORMATION.md) to optimize a common center and a row for each placement. Average the center and rows together over all permutations within groups, relabeling placements accordingly. The constraints are preserved and joint convexity of divergence ensures the largest cost cannot increase. The resulting center chooses each ordered K-tuple within group i uniformly conditional on that group. For any placement in i its event distribution is Pᵢ. Coarsening to the three events gives the lower bound by data processing. Conversely retain the center's conditional probabilities within each cell and change only the cell masses to Q. This attains its divergence. A positive Q on a zero cell has infinite cost. Thus optimization over the much larger plan set is unnecessary.

**A strictly positive cost when both individual costs are zero.** For sizes (2,3), K=2, set α=2/5 and β=1/4. Write p for the first group's center probability and d for binary divergence in bits. The optimum is attained inside [1/4,2/5]. On this interval group one requires d(2/5 || p) because its two events coincide. In group two, tilting completion alone to 1/4 leaves the first-hit probability at 1/4 + (3/4)(1−p)/(2+p), which exceeds 2/5 throughout the interval. Its cost is therefore d(1/4 || (1−p)/3). The first function decreases and the second increases, each vanishing at a different endpoint. Outside this interval the respective binding cost is higher than at the crossing. The unique equal-cost root is

    p ≈ 0.3582717262,     capacity ≈ 0.00537829374 bits.

[Channel reconstruction](price.py) checks all four placements against eight ordered pairs and verifies a positive prior whose output marginal is exactly the proposed center up to floating-point tolerance. This is a statistical information cost for an oracle. It is not the physical length of a message.
