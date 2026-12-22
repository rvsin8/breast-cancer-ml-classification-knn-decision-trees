"""Construct the actual group action and transcript tables on finite examples."""
from itertools import combinations, permutations
from math import comb, factorial
from collections import Counter
from random import Random

def check(m,n,k):
    cases=tuple((g,i) for g in range(m) for i in range(n))
    worlds=[frozenset((g,i) for i in mark) for g in range(m)
            for mark in combinations(range(n),k)]
    cycle=[j for j in range(1,n+1) for _ in range(m)]
    offsets=[(0,)+a for a in combinations(range(1,n),k-1)]
    expected=Counter()
    for mask in combinations(range(1,n+1),k):
        for slot in range(m):
            expected[tuple(u+(m-1)*(mask[0]-1)+slot for u in mask)]+=1
    for seed in range(-1,10):
        def play(world=None,first=0,gaps=()):
            rng=Random(seed)
            remaining=list(cases)
            trace=[]
            times=[]
            active=None
            visits=Counter()
            for t in range(1,m*n+1):
                if seed==-1:
                    # Cycle, then drain the discovered group.
                    g,i=min(remaining,key=lambda c:(c[0]!=active,c[1],c[0]))
                else:
                    # Decision on individual identities depends on past labels.
                    g,i=rng.choice(remaining)
                remaining.remove((g,i))
                visits[g]+=1
                trace.append((g,i,visits[g]))
                if world is None:
                    if t==first:
                        active,start=g,visits[g]
                    label=g==active and visits[g]-start in gaps
                else:
                    label=(g,i) in world
                    if label:active=g
                if label:
                    times.append(t)
                    rng.random()
            return trace,tuple(times)
        zero,_=play(frozenset())
        assert sorted(row[2] for row in zero)==cycle
        seen=set()
        pay=Counter()
        for t,(_,_,j) in enumerate(zero,1):
            for gap in offsets:
                if j+gap[-1]>n:continue
                trace,times=play(None,t,gap)
                assert len(times)==k and all(t+a<=b for a,b in zip(gap,times))
                state=frozenset(trace[s-1][:2] for s in times)
                assert state in worlds and state not in seen
                assert play(state)==(trace,times)
                seen.add(state)
                pay[times]+=1
        assert seen==set(worlds)
        if seed==-1:assert pay==expected
    # Uniform group translation and a shared permutation of local indices.
    for state in worlds:
        orbit=Counter(frozenset(((g+d)%m,perm[i]) for g,i in state)
                      for d in range(m) for perm in permutations(range(n)))
        assert set(orbit)==set(worlds)
        assert set(orbit.values())=={factorial(k)*factorial(n-k)}
    return 11*len(worlds)

if __name__=='__main__':
    print('Transcript entries tested',sum(check(m,n,k) for m in range(2,5)
          for n in range(1,7) for k in range(1,n+1)))
