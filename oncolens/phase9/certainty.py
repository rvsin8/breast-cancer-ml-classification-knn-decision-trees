"""Direct robust decision-tree recursion for all individual optimal deadlines jointly."""
from itertools import combinations_with_replacement,product
from functools import lru_cache
from conflicts import run
def check(ns,ks):
    neg=tuple(x-y for x,y in zip(ns,ks))
    K=sum(ks)
    @lru_cache(None)
    def guaranteed(n,k,r):
        if r<=0:return 0
        return 1+min(max(guaranteed(n1,k1,r-y) for n1,k1,y in children(n,k,i))
                     for i,x in enumerate(n) if x)
    def children(n,k,i):
        for y,possible in enumerate((n[i]-k[i],k[i])):
            if possible:
                n1=list(n);k1=list(k)
                n1[i]-=1;k1[i]-=y
                yield tuple(n1),tuple(k1),y
    deadlines=[guaranteed(ns,ks,r) for r in range(1,K+1)]
    @lru_cache(None)
    def meet(n,k):
        if sum(k)==0:return True
        if sum(ns)-sum(n)>=deadlines[K-sum(k)]:return False
        return any(all(meet(n1,k1) for n1,k1,_ in children(n,k,i)) for i,x in enumerate(n) if x)
    predicted=all((a-b)*(c-d)<=0 for a,c in zip(ks,neg) for b,d in zip(ks,neg) if c*d>0)
    assert meet(ns,ks)==predicted,(ns,ks,deadlines)
    # Robust optimal additive delay via raw label recursion.
    @lru_cache(None)
    def delay(n,k):
        if sum(k)==0:return 0
        r=K-sum(k)
        return min(max(max(delay(n1,k1),sum(ns)-sum(n)+1-deadlines[r] if y else 0)
                   for n1,k1,y in children(n,k,i)) for i,x in enumerate(n) if x)
    # Independent prefix DP using the individual deadlines.
    @lru_cache(None)
    def dp(mask):
        if not mask:return 0
        choices=[i for i in range(len(ks)) if mask>>i&1]
        a=sum(ks[i] for i in choices)
        b=sum(neg[i] for i in choices)
        return min(max(dp(mask^(1<<i)),b+(a-ks[i]+1)-deadlines[a-ks[i]]) for i in choices)
    v=dp((1<<len(ns))-1)
    assert v==delay(ns,ks) and (v==0)==predicted
    return v
if __name__=='__main__':
    r=[check(ns,ks) for m in range(2,5) for ns in combinations_with_replacement(range(1,8),m)
       if sum(ns)<=11 for ks in product(*(range(1,n+1) for n in ns))]
    from collections import Counter
    print('tested, counts by minimum delay',len(r),dict(sorted(Counter(r).items())))
    for ns,ks,a,b in [((2,4),(1,2),(1,2),(2,4)),((3,4),(2,2),(2,3),(3,5))]:
        print(ns,ks,a,b,run(ns,ks,[a]),run(ns,ks,[b]),run(ns,ks,[a,b]))
