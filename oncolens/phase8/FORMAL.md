# The joint search law from individual decisions

Let a finite roster be partitioned into groups of sizes nᵢ. One group contains all K ≥ 1 positives. Labels are fixed. Each query reveals an individual label immediately without error. Complete the review after the final deadline so that the discovery vector has length K. We consider utility functions whose value cannot decrease when discoveries move earlier. Give zero utility to histories with the wrong number of hits. The Lean relation Early compares only equal-length vectors, so this zero extension preserves monotonicity.

## Sum over placements

List in descending order the multiset containing 0 through nᵢ−1 for each group i. Write jₜ for entry t starting at 1. For the uniform distribution on admissible placements, the optimum expected utility is

    Σₜ Σ_{1≤d₂<⋯<d_K≤jₜ} u(t,t+d₂,…,t+d_K) / Σᵢ C(nᵢ,K).

The denominator weights each group in proportion to its number of feasible placements. This is a Bayesian optimum for unequal sizes. It need not be a worst-case optimum when group sizes differ. Empty sums are zero and a feasible placement must exist to normalize. With K=1 there is one empty suffix at each slot.

1. **Individual labels.** Full requires that each node remove one available individual and that both continuations exhaust the rest. Reordering is allowed independently on every branch. The cube sum gives every active-group assignment once while all other labels are false. The weight of every assignment with K hits is one. The empty assignment repeated across groups contributes zero.
2. **Deferred decisions.** The proof of uniform permutes the remaining roster to move the chosen individual to the front. For each of the two labels that coordinate stays fixed through all subsequent queries. Induction thus gives one copy of every local Boolean string even for adaptive orders. No hypothesis of uniform observed outcomes is supplied.
3. **First discovery.** Until the first positive the algorithm traces its all-negative path. Afterward each later local rank needs at least that many more global steps. The theorem reduction upper bounds any tree by consuming the local suffix immediately. The theorem expand sums over the first hit position. At slot t with j group members left, R sums utility over all j-bit suffixes.
4. **Exchange.** Extending j to j+1 leaves all old rewards unchanged when appending a final zero. The suffixes ending in one add an earlier-is-better reward. Thus the gain from moving to a larger j is greatest at earlier times. The theorem monge and insertion sort improve every schedule. The theorem canonical shows the sorted rank list depends only on group counts, and universal gives the upper bound.
5. **Attainment.** Start with a clean roster arranged by decreasing remaining count. Such an order is obtained by listing each group's cases with tags nᵢ−1 down to zero and sorting all cases by decreasing tag. The tags agree with actual remaining counts since order within each group is preserved. Follow that roster until a hit, then review all remaining members of its group before other cases. The lower bound uses a literal decision tree. Theorems drainFull and followFull check legality. Theorems tight and attain establish equality.

For equal sizes m groups of n, the list has m copies of each j from n−1 down to zero. Put t=m(r−1)+L, 1≤L≤m. Then j=n−r. Every suffix above corresponds to exactly one K-subset with first rank r and later ranks r+dᵢ. Thus if U is a uniform sorted K-subset of 1,…,n and L is uniform on 1,…,m independently,

    Dᵢ = Uᵢ + (m−1)(U₁−1) + L−1.

No lottery can beat the uniform average in its worst placement. Randomize the roster by a cyclic shift of the groups and a common uniform permutation of within-group indices before applying the attaining tree. Each fixed placement maps to every possible placement exactly K!(n−K)! times, proving the matching worst-placement guarantee. A single lottery works for all earlier-is-better utilities.

## Exact verification boundary

The Lean target is the unnormalized sum, with finite natural rewards and a roster supplied in descending remaining-count order. The sorted-order test concerns only the input roster. It says nothing about outcomes or the competing policy. Every competing tree is quantified, and the attaining tree is explicit. Restricting to natural rewards includes deadline indicators and scaled nonnegative rational rewards. No information divergence or clinical model enters the Lean statement.

The construction of a sorted roster from a list of sizes, normalization by binomial counts, the change of indices to the displayed random variables and counting the permutation fibers above are mathematical arguments. Phase 7 verifies the general symmetry step under orbit hypotheses. No single Lean theorem here constructs those permutations and proves their orbit counts from m,n,K alone. This distinction matters for any claim about complete machine certification of the normalized minimax formula.
