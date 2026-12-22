"""Exact integer checks. Standard Python 3.10+. No training or clinical data."""
from math import comb
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from collections import Counter

def C(n,k):
    return comb(n,k) if 0<=k<=n else 0

def distribution(m,n,k,r):
    # Number of equally likely worlds for each discovery time.
    h=Counter()
    for j in range(1,n-k+2):
        for u in ([j] if r==1 else range(j+r-1,n-k+r+1)):
            mult=C(n-j,k-1) if r==1 else C(u-j-1,r-2)*C(n-u,k-r)
            for slot in range(m):
                h[u+(m-1)*(j-1)+slot]+=mult
    assert sum(h.values())==m*C(n,k)
    assert max(h)==m*(n-k)+r+m-1
    return h

def cdf(h,B):
    return F(sum(v for t,v in h.items() if t<=B),sum(h.values()))

def exhaustive(m,n,k):
    # Explicit posterior over placements. Every next individual is a legal
    # choice both before AND after success. No round-robin assumption.
    worlds=tuple(sum(1<<(i*n+j) for j in subset)
                 for i in range(m) for subset in combinations(range(n),k))
    @lru_cache(None)
    def solve(available,worlds,b,r):
        if not worlds or r==0: return len(worlds)
        if b<r: return 0
        best=0
        for i in range(m*n):
            bit=1<<i
            if available&bit:
                hit=tuple(w for w in worlds if w&bit)
                miss=tuple(w for w in worlds if not w&bit)
                best=max(best,solve(available^bit,hit,b-1,r-1)+solve(available^bit,miss,b-1,r))
        return best
    count=0
    for r in range(1,k+1):
        h=distribution(m,n,k,r)
        for b in range(m*n+1):
            assert F(solve((1<<(m*n))-1,worlds,b,r),len(worlds))==cdf(h,b)
            count+=1
    solve.cache_clear()
    return count

def bellman(m,n,k):
    # Independent state compression on no-hit histories. On hit use
    # hypergeometric counts for the remaining draws in that group.
    count=0
    for r in range(1,k+1):
        @lru_cache(None)
        def best(left,b):
            if b<r:return 0
            values=[]
            for a in set(left)-{0}:
                z=list(left)
                z.remove(a)
                z.append(a-1)
                d=min(b-1,a-1)
                hit=sum(C(d,i)*C(a-1-d,k-1-i) for i in range(r-1,k))
                values.append(hit+best(tuple(sorted(z)),b-1))
            return max(values)
        h=distribution(m,n,k,r)
        for b in range(m*n+1):
            assert F(best((n,)*m,b),m*C(n,k))==cdf(h,b)
            count+=1
        best.cache_clear()
    return count

if __name__=='__main__':
    print('Individual action checks',sum(exhaustive(m,n,k) for m in range(2,5)
          for n in range(1,11//m+1) for k in range(1,n+1)),flush=True)
    print('Grouped action checks',sum(bellman(m,n,k) for m in range(2,6)
          for n in range(1,9) for k in range(1,n+1)),flush=True)
    m,n,k=4,25,4
    H=[distribution(m,n,k,r) for r in range(1,k+1)]
    for B in [5,10,20,25,40,60,80,88,90,91]:
        tails=[cdf(h,B) for h in H]
        print(B,*[round(float(x),6) for x in [*tails,sum(tails),k-sum(tails)]])
