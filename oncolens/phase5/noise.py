"""Bayes decision trees for iid sensitivity, specificity 1 and no retests."""
from math import comb
from itertools import combinations
from fractions import Fraction as F
from functools import cache

def check(n,k,r,b,p):
    N=2*n
    bits=[1<<j for j in range(N)]
    worlds=[sum(a) for i in (0,n) for a in combinations(bits[i:i+n],k)]
    @cache
    def go(av,weight,left,hits):
        if hits>=r: return sum(weight)
        if hits+left<r or not any(weight):return 0
        v=0
        for bit in bits:
            if av&bit:
                yes=tuple(w*p if state&bit else 0 for state,w in zip(worlds,weight))
                no=tuple(w-s for w,s in zip(weight,yes))
                v=max(v,go(av^bit,yes,left-1,hits+1)+go(av^bit,no,left-1,hits))
        return v
    actual=go((1<<N)-1,(F(1,len(worlds)),)*len(worlds),b,0)
    go.cache_clear()
    expected=F(0)
    for j in range(r,k+1):
        count=sum(a[r-1]+a[0]-1+slot<=b
                  for a in combinations(range(1,n+1),j) for slot in range(2))
        expected+=comb(k,j)*p**j*(1-p)**(k-j)*F(count,2*comb(n,j))
    assert expected==actual,(expected,actual)

if __name__=='__main__':
    tests=0
    for n in [2,3]:
        for k in range(1,n+1):
            for r in range(1,k+1):
                for b in range(1,2*n+1):
                    for p in [F(1,3),F(3,4)]:
                        check(n,k,r,b,p)
                        tests+=1
    print('Sensitivity checks',tests)
