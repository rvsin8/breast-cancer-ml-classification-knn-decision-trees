# When discovery deadlines conflict
## Sharp guarantees for adaptive search in grouped populations

Research manuscript for review   /   22 December 2026

A reviewer can be asked both to find a first missed case quickly and to recover every missed case within a small budget. Can the same policy achieve each target’s individual optimum? We study fixed hidden labels, immediate exact tests and arbitrary randomized review orders. The number of positives is known. We distinguish a guarantee for every placement from an average over placements.

## Abstract
When K positives lie in one unknown group, we characterize the exact tradeoff between a hit on the first query and completion in K queries. One policy maximizes every earlier-is-better reward precisely when K is one or the feasible groups have equal size. For an arbitrary family of group count vectors we reduce the two-goal problem to a finite allocation over a count vector and a starting group. We also give an equivalent dual formula.

When counts are known within each group, the two extreme goals are always compatible. Intermediate deadlines can still conflict. We characterize when every individually optimal certainty deadline is attainable simultaneously and give a subset recurrence for the minimum additional reviews required. The proof reduces a decision tree to the order in which groups first produce positives on an adversarial transcript.

## A five-case example
Two positives are hidden together in a group of size two or three. Starting in the smaller group with probability 2/5 maximizes the worst chance of an immediate hit. Starting there with probability 1/4 maximizes the worst chance of finding both in two queries. No lottery can make both choices.

> First-hit optimum    40%     •     Completion optimum    25%
> At first-hit optimality, completion falls to at most 20%.

This is a finite search problem. The example does not model an actual diagnostic test. The medical motivation is a review queue with limited resources, where concentration of errors is uncertain. The results depend on explicit assumptions about possible label placements.

---
# Model and the two extreme deadlines
A world is a K-element subset of a finite roster, with K ≥ 1. A policy selects distinct cases sequentially using previously disclosed labels and private randomization independent of the world. The adversary fixes the world before the random tape is drawn. Let Dᵣ be the query number of discovery r. We can extend any stopped policy to exhaust the roster. Only queried cases count. A reward is earlier-is-better if decreasing any discovery time cannot lower it.

The targets α and β bound P(D₁ = 1) and P(Dₖ = K) from below in every world, where the subscript k in Dₖ denotes K. These are two marginal constraints on one policy. All probabilities are over the reviewer’s coins.

## Theorem 1. One affected group
Assume all positives lie in one group and allow every K-subset of every feasible group. Discard groups smaller than K. For the remaining m ≥ 1 groups write nᵢ for size, Cᵢ = binom(nᵢ,K), N = Σ nᵢ and S = Σ Cᵢ. Nonnegative targets are feasible exactly when

> Σᵢ max{ α nᵢ / K,  β Cᵢ }  ≤  1.                                      (1)

## Proof
Write pᵢ for the probability of starting in group i. A fixed first item in that group belongs to binom(nᵢ−1,K−1) of its Cᵢ worlds. Averaging the first-hit guarantee over those worlds gives α ≤ pᵢ K/nᵢ. For each fixed random tape, a successful completion in K queries can occur only on the branch receiving K consecutive positive answers. That branch identifies a single set of cases. At most one placement in group i can win, and none can win if the first query lies elsewhere. Summing completion probabilities over the group gives β Cᵢ ≤ pᵢ. The first masses sum to at most one, proving necessity.

Conversely, reserve each group the larger of its two requirements and distribute any surplus. Draw a group using these probabilities. Test its members in uniformly random order first. Every world in group i now has success probabilities pᵢ K/nᵢ and pᵢ/Cᵢ. This proves sufficiency.

For sizes in increasing order the larger requirement switches from the first to the second at most once, since Cᵢ/nᵢ is nondecreasing. Thus for 0 ≤ α ≤ K/N the upper frontier is the minimum over 0 ≤ j < m of

> (1 − α Σ(i≤j) nᵢ / K) / (Σ(i>j) Cᵢ).                          (2)

---
# From two goals to every reward
## Theorem 2. One affected group, universal optimality
There is a single policy maximizing the worst-placement expectation of every earlier-is-better reward if and only if K = 1 or all feasible groups have equal size.

## Necessity
The separate maxima in (1) are K/N and 1/S. At these values the first masses must dominate both probability vectors (nᵢ/N) and (Cᵢ/S). Both sum to one, so they must coincide. For K ≥ 2 the ratio Cᵢ/nᵢ = binom(nᵢ−1,K−1)/K is strictly increasing with size by Pascal’s identity. Thus unequal sizes preclude simultaneous optimality even for the two indicator rewards. For K = 1, averaging over a uniform hidden case bounds any policy by the reward of a uniform position. Random order attains this bound everywhere.

## Sufficiency for equal sizes
For m equal groups of size n, cycle through groups until a hit, then review the rest of that group immediately. Randomize the group order and each internal order uniformly. For every fixed placement the discovery vector has the law

> Dᵣ = Uᵣ + (m−1)(U₁−1) + L−1,                                     (3)

where U is a uniform ordered K-subset of 1 through n and L is an independent uniform integer from 1 through m. Here “ordered” means sorted increasingly.

To prove optimality, fix a tree and average over uniform placements. Within an affected group, its successive labels are a uniform binary word of weight K. Conditional on the past, unqueried members remain exchangeable. Until a first hit the tree follows its negative branch. If the first hit is at t with j members of that group left, immediate continued testing there can only accelerate later hits. The unnormalized contribution R(j,t) therefore sums the reward at (t,t+d₂,…,t+dₖ) over all increasing K−1 offsets between 1 and j.

Increasing j adds only terms with the new last offset. Each added term decreases weakly as t increases. Exchanging adjacent inverted j values thus favors the larger first. The path includes one copy of each residual count n−1 through 0 per group. Cycling sorts this list and attains the upper bound. The uniform average bounds the worst placement for every lottery, and randomization gives (3) at each placement. This completes the proof.

---
# Several potentially affected groups
Let C be a nonempty finite family of feasible count vectors h, all with sum K, on groups of positive sizes nᵢ. All arrangements with these counts are allowed. Define M(h) as the product of binom(nᵢ,hᵢ) and S as the sum of M(h) over the family.

## Theorem 3. Exact allocation
Introduce nonnegative masses x(c,i) only when c belongs to C and cᵢ > 0. Require total mass one. Write pᵢ for the sum over c of x(c,i). The two marginal guarantees hold for some policy exactly when, for each h in C,

> Σᵢ pᵢ hᵢ/nᵢ ≥ α,                  Σᵢ x(h,i) ≥ β M(h).                   (4)

Discard cases in no placement. Fix a random tape. Replace the tree by its all-positive K-tuple, retaining the first query. If the tuple is inadmissible, substitute any allowed placement containing that first case. The original tuple could never complete successfully. A useless first case, if retained, can likewise be replaced with any allowed tuple. These changes cannot lower either indicator. Let x record the tuple type and first group. Averaging over each type h gives (4). Conversely draw a pair (c,i), a uniform placement of type c, then a uniform first item among its members in group i. Review the remaining chosen members next. Its first item is uniform in i, and the unordered tuple is uniform within c. This attains (4) at each placement.

## Dual frontier
For 0 ≤ β ≤ 1/S and any probability vector λ on types let vᵢ be the λ-average of hᵢ/nᵢ. The maximum feasible α is the minimum over λ of

> (1 − βS) maxᵢ vᵢ  +  β Σ(c) M(c) max { vᵢ : cᵢ > 0 }.              (5)

Apply finite minimax to the bilinear first-hit payoff on the feasible allocation polytope and the type simplex. For fixed λ each mandatory mass β M(c) chooses its best allowed first group. The remainder chooses the global best group, which occurs in at least one type. This proves (5).

If counts are known exactly there is only one type. Starting a uniformly drawn placement in a group of highest positive fraction attains both individual optima. The next result shows why this does not settle intermediate deadlines.

---
# Exactly known counts
Let aᵢ be the known number of positives and bᵢ the number of negatives in group i. Omit zero-positive groups. Write A(J) and B(J) for sums of aᵢ and bᵢ over a set J. Define H(r) as the least B(J) with A(J) ≥ r. The smallest certain budget for discovery r alone is

> T(r) = r + H(r).                                                          (6)

Reviewing a minimizing set suffices. Conversely, answer the first bᵢ requests in each group negatively and every later request positively. For any fixed deterministic tree this defines a consistent placement by completing the labels after the run. Every productive group has already used its full negative count. This proves (6). Any randomized policy meeting finitely many almost-sure guarantees on finitely many placements has a common seed meeting all of them, by intersecting finitely many probability-one events.

## Theorem 4. Exact delay for one common policy
Let δ be the minimum nonnegative integer such that all discoveries r are guaranteed by T(r)+δ. For each permutation let Jⱼ be its first j groups, J₀ empty. Then

> δ = min over orders  max over j  [ B(Jⱼ) − H(A(Jⱼ₋₁)+1) ].       (7)

For necessity take the negative-first transcript above and order groups by their first positive. By hit A(Jⱼ₋₁)+1 at least j groups have yielded hits, so at least B(Jⱼ) negative queries have occurred. For sufficiency review whole groups in the specified order. For ranks A(Jⱼ₋₁) < r ≤ A(Jⱼ) the delay is at most B(Jⱼ)−H(r). Since H is nondecreasing, the earliest rank of that block is the binding one. This proves (7) for adaptive and randomized reviewers alike.

## Computing the price
Set F(empty) = 0. For each nonempty J, try every possible last group i. With P equal to J minus i, take

> F(J) = min over i in J  max { F(P), B(J) − H(A(P)+1) }.           (8)

The last term depends only on P and J. Induction on the number of groups proves that F on the full set equals δ. Subset sums and H can be precomputed by taking suffix minima of the best cost at each exact capacity. With m productive groups, this takes O(m 2ᵐ + K) time including the recurrence. Store minimizing last choices to reconstruct an optimal order.

---
# When is the delay zero?
## Corollary 5. Opposite ordering
First remove all groups with no negatives, taking their known positives at the start. For the remaining productive groups with strictly positive costs, δ is zero exactly when they can be ordered by nondecreasing bᵢ and simultaneously nonincreasing aᵢ. Equivalently no pair strictly increases in both coordinates.

Free positives only shift the remaining discovery ranks. Placing them first in a block order cannot delay any hit, since their labels are all positive. Conversely a zero-delay order of the reduced instance extends by prepending these groups.

For necessity take a zero-delay order in (7). For adjacent groups i,j after prefix P, if bⱼ < bᵢ then P together with j covers A(P)+1 more cheaply than the prescribed next prefix. If aⱼ > aᵢ then P together with j covers A(P)+aᵢ+1 more cheaply than the prefix including both groups, since bᵢ > 0. Each contradicts zero delay. Conversely in an oppositely sorted order the first j groups maximize capacity and minimize cost among j-element subsets. Covering A(Jⱼ₋₁)+1 requires at least j groups, hence costs at least B(Jⱼ). Equation (7) gives equality.

## A conflict invisible at the endpoints
Consider (a,b) pairs (1,1) and (2,2). Either of the deadlines D₁ ≤ 2 and D₂ ≤ 4 is certain in isolation. Querying the smaller group first can cost five reviews to reach the second hit. Starting with the larger group can cost three for the first. Equation (7) gives δ = 1. The two endpoint probabilities from Theorem 3 are nevertheless simultaneously optimal.

## A further separation
For (a,b) pairs (2,1) and (2,2) all certainty deadlines are compatible. Yet the separate optimal probabilities of D₂ ≤ 3 and D₃ ≤ 5 are 1 and 17/18. The largest sum of these two probabilities under a uniform placement is 17/9, less than 35/18. Thus compatibility of certainty deadlines does not imply universal stochastic optimality.

These rational values come from the Bellman computation on the following page. It permits interleaving and uses the full history. They are finite computational results, independent of the analytic proof of Corollary 5.

---
# Verification and scope
## Exact rational computation
For known counts and a uniform placement, after each history the remaining labels are uniform within the unqueried members of each group. For a chosen group with x remaining cases and y positives, branch on a hit with probability y/x and a miss with probability 1−y/x. Delete the tested case, decrement y on a hit, and record the cumulative hit count. Maximize the resulting expected continuation over nonempty groups. At the last deadline return the sum of the event indicators. This finite recursion uses exact rational arithmetic in conflicts.py.

The uniform-prior optimum is also the minimax value of any one such reward. Randomly permuting case identities inside each group before running a maximizing tree sends each fixed placement to a uniform one. The resulting tree lottery has the same expected reward at every placement. An upper bound for a sum of rewards therefore rules out jointly attaining their larger separate optima.

## Independent computational checks
The literal-tree test covers 59 single-group-model instances and 649 LP comparisons, with both continuations independently varied. The multiple-group test covers 608 families, comparing (4) with explicit ordered choices in 2,432 LP checks and (5) in 1,824 more. Floating-point LP tolerance was 10⁻⁸. These checks include the endpoints and selected interior points.

The robust recursion tests every possible label branch, without requiring groups to be consecutive. For 1,655 known-count instances it agrees with (7) and Corollary 5. Of these instances 1,435 need no delay, 205 need one extra review and 15 need two. These are counts on a finite enumeration grid, with no sampling interpretation.

## Formal scope
Lean checks the reduction from legal full-depth trees to linear orders for the two events, regular incidence counts, and the integer-scaled allocation and incompatibility argument. The regular-game statement takes explicit incidence hypotheses. The identification of concrete subset families with these inputs, normalization, and the relabeling construction in Theorem 2 use written arguments. Theorems 3–4 and Corollary 5 have written proofs and computational checks. No complete machine verification of the entire paper is claimed.

## Limits of interpretation
The results assume exact, immediate labels, unit cost, fixed counts and a specified family of placements. Multiple affected groups in retrospective data motivate extending the model. A policy that relies on knowing these groups or counts would require separate prospective evaluation. No outcome improvement or clinical deployment claim is made.

---
# Relationship to prior work
The objectives differ from minimizing expected total search cost [1,2]. The first-hit and completion constraints are simultaneous worst-placement guarantees. Equation (4) is a symmetry reduction of a finite linear program. At β = 1/S, the mandatory type masses must be distributed among admissible starting groups. For a prescribed first-group marginal this is a transportation feasibility problem covered by classical network flow [3].

The closest structural precedent for the certainty problem is incremental knapsack [4]. Give each group weight bᵢ and value aᵢ. A fixed ordering induces a prefix at each negative budget. Let V(c) denote optimal capacity at budget c. The inequality H(r) ≤ c is equivalent to V(c) ≥ r. Consequently zero delay means that one order is optimal at every budget. More generally δ is the smallest horizontal budget shift that lets the ordered prefix match every V(c). This is an additive inverse formulation. Models permitting rejected items to be skipped [5] have different feasibility rules.

This relationship reduces the scope of possible originality. The useful claims are the reductions from adaptive review, the explicit tradeoffs and the separation examples. The authorship and priority of a first general result are not asserted. The accompanying audit gives the search terms, closest overlaps and unresolved questions.

## References
[1] T. Lidbetter (2013). Search Games with Multiple Hidden Objects. SIAM Journal on Control and Optimization. DOI 10.1137/120893938.

[2] T. Lidbetter and K. Lin (2019). Searching for Multiple Objects in Multiple Locations. European Journal of Operational Research 278, 709–720. arXiv 1710.05332.

[3] D. Gale (1957). A theorem on flows in networks. Pacific Journal of Mathematics 7, 1073–1082.

[4] Y. Disser, M. Klimm, A. Lutz and D. Weckbecker. Fractionally Subadditive Maximization under an Incremental Knapsack Constraint with Applications to Incremental Flows. SIAM Journal on Discrete Mathematics. DOI 10.1137/23M1569265. Preprint arXiv 2106.14454.

[5] Y. Disser, M. Klimm, N. Megow and S. Stiller. Packing a Knapsack of Unknown Capacity (2017). SIAM Journal on Discrete Mathematics 31. DOI 10.1137/16M1070049.

## Reproducibility
Proof sources, scripts, outputs and the audit accompany this draft in oncolens/phase9. The manuscript uses no patient-level data. Earlier clinical analyses are contextual and supply no parameters to the proofs.
