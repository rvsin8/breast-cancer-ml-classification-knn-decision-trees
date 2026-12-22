"""Compare the Lean bundle expansion to an independent labeled-tree DP."""
from itertools import combinations, combinations_with_replacement, product
from functools import lru_cache
from collections import Counter
from math import comb

def test(ns,k):
    n=sum(ns)
    groups=[range(sum(ns[:i]),sum(ns[:i+1])) for i in range(len(ns))]
    worlds=tuple(sum(1<<i for i in parts) for g in groups for parts in combinations(g,k))
    if not worlds:return (0,0)
    slots=sorted([j for size in ns for j in range(size)], reverse=True)
    law=Counter((t,)+tuple(t+i for i in future)
                for t,j in enumerate(slots,1) for future in combinations(range(1,j+1),k-1))
    assert sum(law.values())==len(worlds)
    if len(set(ns))==1:
        m=len(ns)
        explicit=Counter(tuple(x+(m-1)*(u[0]-1)+s for x in u)
                         for u in combinations(range(1,ns[0]+1),k) for s in range(m))
        assert explicit==law
    count=0
    for dl in combinations(range(1,n+1),k):
        @lru_cache(None)
        def dp(left,ws,h):
            if not ws or h==k:return len(ws)
            if n-left.bit_count()>=dl[h]:return 0
            def query(bit):
                y=tuple(w for w in ws if w&bit)
                no=tuple(w for w in ws if not w&bit)
                return dp(left^bit,y,h+1)+dp(left^bit,no,h)
            return max(query(1<<i) for i in range(n) if left>>i&1)
        goal=sum(mult for d,mult in law.items() if all(x<=y for x,y in zip(d,dl)))
        assert dp((1<<n)-1,worlds,0)==goal,(ns,k,dl)
        dp.cache_clear()
        count+=1
    return (1,count)

for equal in (True,False):
    rows=[test(ns,k) for m in (2,3,4) for ns in combinations_with_replacement(range(1,7),m)
          if sum(ns)<=8 and (len(set(ns))==1)==equal for k in range(1,max(ns)+1)]
    print('equal sizes',equal,'instances and deadline vectors',tuple(map(sum,zip(*rows))))
