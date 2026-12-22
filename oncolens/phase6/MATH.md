# Sharp review budgets for arbitrary group counts

## Game and information

There are m disjoint groups of sizes nᵢ. A fixed hidden placement contains kᵢ positives in group i. The reviewer knows a nonempty family C of possible count vectors, not the placement. Each test chooses one previously untested individual and immediately reveals the true label. Only positives actually tested count. The goal is to find r positives with certainty, including against the worst placement. Costs are unit costs. If some allowed total is below r, the answer is infinity. These results apply to the certainty objective, not the entire distribution of discovery times.

## Theorem 1 • Counts known group by group

For arbitrary counts, including zeros, the exact budget is

    B*(n,k,r) = r + min { Σᵢ∈S (nᵢ − kᵢ)  |  Σᵢ∈S kᵢ ≥ r }.

The minimum over the empty family is infinity. The empty set gives zero for r=0. This is a minimum-cost covering knapsack with costs equal to negative counts.

**Upper bound.** Test only groups in a minimizing set until the r-th positive. There are enough positives and at most the stated number of negatives across these groups.

**Lower bound.** Fix a deterministic decision tree. In each group answer the first nᵢ−kᵢ queries negative, then positive. This transcript is consistent with a fixed placement, including if the tree interleaves groups. Every group yielding a positive has paid all its negatives. These groups together have capacity at least r at the first time the goal is reached. Their cost lower-bounds the actual negative count. Add r. With finitely many placements, a randomized strategy succeeding almost surely on each would have a common full-measure set of deterministic seeds succeeding on every placement. Hence the same bound applies.

For computation, let D(t) be minimum negative cost for at least t positives. Start with D(0)=0 and infinity otherwise. For each group, using the previous row, replace D(t) by min(D(t), nᵢ−kᵢ + D(max(0,t−kᵢ))). This takes O(mr) time and O(r) storage. The reference solver uses subset enumeration for independent checks.

## Theorem 2 • Active groups unknown, yields heterogeneous

Suppose group i is either inactive or contains exactly aᵢ positives, where 1 ≤ aᵢ ≤ nᵢ. Let A be an arbitrary family of possible active sets. No independence is required. Write Aᵢ⁺ and Aᵢ⁻ for its restrictions to worlds with i active or inactive. Let L be groups not yet inspected.

The exact budget is r + F(L,A,r). F counts only negatives. F=0 when the target is met, and F=∞ if the remaining target is impossible in a possible world. Otherwise

    F(L,A,r) = min over i in L of
      nᵢ−aᵢ + max {
        F(L minus i, Aᵢ⁺, r−aᵢ),
        1 + F(L minus i, Aᵢ⁻, r)
      }.

Omit impossible branches. This is a recursion over group crossings, not over individual test histories.

**Upper bound.** Follow a minimizing choice. Test group i until all its positives are collected, r is met, or nᵢ−aᵢ+1 negatives certify inactivity. An active group costs at most nᵢ−aᵢ negatives. An inactive one costs one more. Recurse on the observed branch.

**Lower bound.** Restrict the adversary to the following replies. In every group return nᵢ−aᵢ negatives first. The next test, called its crossing, reveals activity. If active every remaining test is positive, otherwise negative. This gives a valid fixed placement for every deterministic policy and chosen active set. Before crossing, the prefix is identical in both worlds. Simulate the policy in a cheaper game that charges all prefix negatives at the crossing, ignores costs in groups never crossed, and credits the entire active yield at a positive crossing. Crossing decisions can be simulated exactly because the ignored prefix responses are known. This compressed game can only reduce negative cost, and its optimal value is precisely F by backward induction. Together with the upper bound this proves equality. The common-seed argument again applies.

## Theorem 3 • Arbitrary count uncertainty

Now allow any C, including multiple possible positive counts within the same group. For observed positive counts x and negative counts y retain

    C(x,y) = { k in C | xᵢ ≤ kᵢ ≤ nᵢ−yᵢ for every i }.

Let V=0 if enough positives have been found, and V=∞ if a remaining possible world has fewer than r total positives. Otherwise

    V(x,y) = 1 + min over i with xᵢ+yᵢ<nᵢ of
       max { V(x+eᵢ,y), V(x,y+eᵢ) }.

Discard children with empty compatible family. B*=V(0,0). At most the product of (nᵢ+1)(nᵢ+2)/2 states is needed.

**Proof.** Within each group all assignments to untested individuals consistent with a surviving count vector remain possible. For any chosen individual, a positive branch exists precisely when the incremented constraints permit it, and likewise for a negative. Each surviving branch extends to a fixed full assignment by filling the remaining capacities. Relabeling unseen individuals within each group preserves the entire continuation game. Backward induction on remaining tests therefore gives the displayed recursion for arbitrary adaptive policies. Choosing a minimizing branch policy attains it. An adversary following maximizing feasible children can complete the final history to one fixed placement. The Lean proof in Threshold.lean treats individual identities directly and proves the budget test equivalent to the existence of a legal policy. The count-state compression above is a written proof.

If only total K is known and any distribution is possible, B*=N−K+r for 1 ≤ r ≤ K. At most N−K negatives exist and an adversary can put them first. For r=0 the budget is zero.

## Worked comparison

Sizes (3,5,7), seven positives. Entries are guaranteed tests for finding r.

| Information available | r=1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Counts (1,2,4) known in that order |3|5|6|7|10|12|15|
| Same counts, assignment unknown |3|7|8|9|12|14|15|
| Only total known |9|10|11|12|13|14|15|

The family of possible counts must be set before labels are revealed. Using eventual outcomes as known counts in a live queue would leak the answer. These formulas establish game values and are not a claim of publication priority.
