# Reading the Lean statements

The files use only Lean core imports. Run them separately. The independent Python checks do not discharge any proof obligations. No tactic imports external LP output.

## From adaptive queries to a finite game

Trees.lean defines full depth-K decisions with no repeated case on a path. For any legal tree, AllHits.compress replaces it by a legal fixed sequence following the all-positive branch. This preserves the two Boolean indicators for **every** labeling. AllHits.lottery lifts the transformation to lists of equally likely seeds, with repetitions representing rational mixtures. This works even when all-positive completion is impossible. The lemma concerns finding a hit on query one and getting K hits in K queries. A general intermediate deadline need not be preserved.

## A regular incidence representation

Game.lean is self-contained. Its first part proves the binomial arithmetic and the sum-of-maxima criterion. The middle part derives row sums for the lottery and proves the two implications for regular finite games. The final part constructs the lottery from an incidence table. The files used to draft these sections are unnecessary.

- A group of size n+1 with k+1 positives has C = bin(n+1,k+1) feasible placements. Its incidence table has k+1 ones in each placement row and d = bin(n,k) ones in each item column. In the concrete model each placement is a K-subset and each column counts completions of one selected member by k other members. Each placement has one exact match. A Design accepts the cardinalities, degree and match counts as structural inputs. It does not assume an optimal review policy.
- An action in the local relaxed game is a pair (nominated placement, first item). Its first payoff uses membership of the item in the true placement and its completion payoff uses exact equality to the nomination. Arbitrary pairs are allowed for the upper bound, even inconsistent pairs. Each such column earns at most d first successes and one completion across placements. Averaging over actions gives Regular.necessary.
- The attaining list contains one ticket per incidence, always consistent in the concrete model. It has C K tickets. For each true placement there are K d first hits and K completions. Theorems first, finish, onDeals and the definition make justify the constructed lottery. A real policy reviews the designated case, then the remaining nominated cases in any order. Thus the relaxation costs nothing for this model.
- Regular.sharp proves the exact two-coordinate condition for the block game. Regular.designLaw proves the separate maxima can be met together precisely for k = 0 or equal group sizes. No group count or K is hardcoded.

## Scaling and scope

Write L for the list of feasible group sizes minus one, T for a positive total integer mass, and a,b for nonnegative integers. Targets are α = K a/T and β = K b/T. For any rational targets a common T can be chosen. At size n+1, p n is the mass reserved out of T. The constraints are C K a ≤ d p and C K b ≤ p. The binomial identity K C = (n+1)d turns the required mass into max((n+1)a,(n+1)d b). Any excess can be allocated arbitrarily. Duplicate sizes have the same requirement and can be averaged or assigned the common minimum. Arbitrary real lotteries obey the same lower bound by averaging, and real-valued group weights attain it in the paper.

At the individual optima take D = Σ(n+1)d = K S and N = Σ(n+1). Set T = N D, a = D, b = N. Both sums now equal T. Pointwise equality of the requirements is forced by equality in the summed bound. Strict growth of bin(n,k) in n for positive k then gives the obstruction.

## Boundary of the machine proof

The regular-design theorem and legal-tree reduction are separate universal statements. The paper identifies the actual roster with its incidence table by ordinary counting and builds query sequences from consistent tickets. Lean does not generate the K-subset roster from raw sizes, prove that identification, or mechanically connect the two files. The equivalence for arbitrary real group weights and the construction of the transitive relabeling in the earlier all-rewards result are also written steps. This is a machine proof of the incidence-game classification, not a single end-to-end proof of the full manuscript from clinical records. No formal claim is made for the multiple-count recurrence or its associated examples.
