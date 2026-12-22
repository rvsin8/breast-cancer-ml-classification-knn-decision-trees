"""Compute the Boolean-utility frontier of Policies.lean on small games.
A bit is one placement. Keep only inclusion-maximal rows (more wins).
All arithmetic in the final bounds is integral.
"""
from functools import cache
from itertools import combinations
from math import comb

def verify(m,n,k):
    N=m*n
    masks=[sum(1<<(i*n+j) for j in s) for i in range(m)
           for s in combinations(range(n),k)]
    M=len(masks)
    allworlds=(1<<M)-1
    columns=[sum(1<<w for w,mask in enumerate(masks) if mask&(1<<j)) for j in range(N)]
    # Upper certificate. Uniform average against every pure policy.
    # Lower certificate. Independently enumerate transformed cycle scores
    # using the explicit group translation and shared index permutation.
    from itertools import permutations
    actions=[(a,p) for a in range(m) for p in permutations(range(n))]
    tallies=[]
    for mask in masks:
        times=[]
        for a,p in actions:
            remaining={(g,j) for g in range(m) for j in range(n)}
            successes=[]
            active=None
            for t in range(1,N+1):
                g,j=min(remaining,key=lambda pair:(pair[0]!=active,p[pair[1]],(pair[0]+a)%m))
                remaining.remove((g,j))
                if mask&(1<<(g*n+j)):
                    active=g
                    successes.append(t)
            times.append(tuple(successes))
        tallies.append(times)
    D=[tuple(u+(m-1)*(s[0]-1)+g for u in s)
       for g in range(m) for s in combinations(range(1,n+1),k)]
    for deadlines in combinations(range(1,N+1),k):
        @cache
        def rows(av,worlds,h):
            if not worlds or h==k:return (worlds,)
            if N-av.bit_count()>=deadlines[h]:return (0,)
            choices=set()
            for j,c in enumerate(columns):
                if av&(1<<j):
                    a=av^(1<<j)
                    choices.update(x|y for x in rows(a,worlds&c,h+1)
                                   for y in rows(a,worlds&~c,h))
            maximal=[]
            for z in sorted(choices,key=int.bit_count,reverse=True):
                if not any(z|x==x for x in maximal):maximal.append(z)
            return tuple(maximal)
        def wins(sample):
            return sum(all(u<=b for u,b in zip(t,deadlines)) for t in sample)
        optimum=max(z.bit_count() for z in rows((1<<N)-1,allworlds,0))
        assert optimum==wins(D)
        assert all(wins(t)*M==optimum*len(actions) for t in tallies)
        rows.cache_clear()
    return comb(N,k)
if __name__=='__main__':
    print('Two-sided joint deadline certificates',sum(verify(m,n,k)
        for m in range(2,5) for n in range(1,8//m+1) for k in range(1,n+1)))
