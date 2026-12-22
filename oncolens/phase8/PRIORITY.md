# Can the simultaneous-deadline result be claimed as original?

**Decision on 22 December 2026. Do not claim a new general information theorem.** The information reduction is a short consequence of classical stochastic ordering and data processing once the search law is supplied. I found no exact earlier statement tying this particular clustered discovery distribution to the cost of simultaneous deadlines. That leaves priority of the specific search application unresolved. A new proof or a model-specific corollary is distinct from priority for its ingredients.

## An adversarial reduction

Take finite worlds, finite contingent plans and a partially ordered set of outcomes, with better meaning earlier. Assume a lottery q gives the same outcome law P at every world. Assume also that under a prior μ every fixed plan's outcome law is stochastically dominated by P for all increasing functions. These are exactly the two substantive search inputs. The Phase 4 exchange argument supplies the second for a uniform prior, and the relabeled cyclic policy supplies the first. Use complete discovery vectors, extending every policy after its last deadline.

Let J be the joint distribution of the world and selected plan under μ and let M be the product of its marginals. Write S and R for the induced outcome distributions under J and M. Since the plan in M is independent, R is dominated by P. By [Strassen's finite monotone coupling theorem](https://web.vu.lt/mif/s.jukna/EC_Book_2nd/Strassens-theorem.html) there is a randomized map T sending R to P that can only improve an outcome. Since J is absolutely continuous with respect to M, S is absolutely continuous with respect to R, so T also improves S on its entire support. Put Q = ST. In bits, by data processing,

    D(Q || P) ≤ D(S || R) ≤ D(J || M) ≤ channel capacity.

Every increasing reward constraint met in each world is met on average by S, hence also by Q. For the reverse inequality draw an outcome from any feasible Q supported on P, then draw a plan from q conditioned on giving that outcome at the true world. Each resulting row has divergence exactly D(Q || P) from q. The mean divergence to q is mutual information plus the divergence of the output marginal to q, so capacity is no larger. This proves Phase 7 B directly. No exponential duality or regularity assumption is needed. It even handles any upward-closed constraint on the **average** outcome law when evaluated under μ, if that is the target instead of per-world constraints.

## A converse that identifies what must be original

Suppose a finite group acts transitively on worlds, acts on plans and preserves outcomes under simultaneous action. Suppose P is realized by one equalizing lottery. Then the following are equivalent.

1. The one-law KL formula is exact for every finite list of increasing expected-reward targets imposed in every world.
2. Under a uniform world, P dominates every fixed plan's outcome law.
3. For every upward set of outcomes, the best no-information worst-world probability equals its P mass.

**Proof.** The coupling proves 2 implies 1. For 1 implies 3 choose a single upward-set indicator. Zero cost is possible precisely up to its P mass, by compactness and the equality condition for divergence. A capacity-zero channel has identical rows and supplies only independent randomness. For 3 implies 2 randomly relabel a fixed plan by a uniform group element. Against each world the result has that plan's uniform-world distribution, by transitivity. Apply 3 to each upward set and express any increasing function as a constant plus nonnegative multiples of its upper-level indicators. This converse is a derived characterization. No independent priority claim is made for it.

Thus the substantive issue is existence of one stochastically optimal policy. Checking separate marginal deadlines alone is insufficient. For example compare outcome laws uniform on (1,3),(2,4) and on (1,4),(2,3). Both marginals match. Only the first law has positive probability of a first hit by 1 AND a second by 3. Only the second guarantees a first hit by 1 OR a second by 3.

## Citation-level comparison

| Prior result | What follows and what remains |
|---|---|
| [Strassen 1965](https://doi.org/10.1214/aoms/1177700153) and [Lindvall on stochastic domination](https://doi.org/10.1214/ECP.v4-1005) | The existence of the monotone map above is classical. It does not identify an optimal search policy. |
| [Information radius, §12.3](https://www.stat.yale.edu/~yw562/teaching/598/lec12.pdf) and [Csiszár–Tusnády, information geometry](https://dominik-peters.de/archive/csiszar1984.pdf) | The common-center inequality and KL minimization are standard. Coupling plus the row construction already suffices. |
| [Harremoës, rate distortion for compact groups](https://doi.org/10.3390/e11020222) | Invariance and optimizing a partition function are precedents. Symmetry of worlds alone does not equate distinct plan orbits. |
| [Duan, Severini and Winter, Proposition 9](https://arxiv.org/abs/1502.02987) | Direct collision for a probability-one incidence constraint, including a conjunction required with certainty. It does not by itself settle several fractional targets. |
| [Lidbetter, Search Games with Multiple Hidden Objects](https://doi.org/10.1137/120893938) | Multiple hidden objects and optimal search costs predate this work. Its expected cost criterion alone cannot establish joint stochastic order. |
| [Guessing Based on Compressed Side Information](https://www.ee.technion.ac.il/people/merhav/papers/p222.pdf) and [hierarchical guessing](https://ronny.cswp.cs.technion.ac.il/wp-content/uploads/sites/54/2016/05/hguess.pdf) | Rate-limited hints, multiple stages and distortion are established. Compare asymptotic guessing moments with finite per-placement probabilities under a worst-prior capacity charge. |
| [Phase 7 comparisons](../phase7/PRIORITY.md) | Includes Fano, gain leakage, rational inattention, hard distortion, search with predictions and active search. These are additional reasons to avoid priority claims for the ingredients. |

The targeted search included combinations of multiple distortion constraints, simultaneous utility, stochastic domination, multiple hidden objects, deadline search, guessing with side information, hierarchical guessing, and minimax rate distortion. Sources were screened at varying depths including abstracts, indexed passages and theorem statements. This is not exhaustive citation chaining or a guarantee that an equivalent search result has never appeared. An exact priority challenge should seek equal-sized groups with a single affected group, arbitrary within-group placements, instantaneous feedback, a simultaneous stochastic optimum over the whole discovery vector and its conversion to an information budget. A prior theorem on the search law alone would also materially reduce the contribution.

A further search across Bayesian urn search and boxes without replacement found [Assaf and Zamir (1987)](https://doi.org/10.1016/0167-6377(87)90050-2). Their abstract concerns finding one of several objects and failure of a greedy rule in general discrete settings. It provides a caution against generalizing beyond our placement law. It does not document this joint-deadline formula. The unequal-size uniform-placement version developed here also needs its own priority review before it can be claimed as new.

## The sharpened boundary

[BOUNDARY.md](BOUNDARY.md) adds an explicit obstruction to a universal baseline law. Searches combining Pareto search, multiple hidden objects, minimax discovery by budget, first versus last target and deadline tradeoffs found [prediction consistency versus robustness](https://arxiv.org/abs/2401.01149) and [expected time to find multiple objects](https://doi.org/10.1137/120893938). Neither abstract describes the feasibility inequality in BOUNDARY.md. The proof uses elementary averaging over a partition and a single positive branch. A general simultaneous fractional covering theorem could subsume this inequality. Treat the exact classification as a candidate application, with no priority claim.
