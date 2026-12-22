"""All-negative word counting and independent delayed-feedback decision tree."""
from functools import cache
from itertools import combinations
from math import comb
from fractions import Fraction as F

def words(left,b):
    if not b:
        yield ()
        return
    for i,a in enumerate(left):
        if a:
            for tail in words(left[:i]+(a-1,)+left[i+1:],b-1):
                yield (i,)+tail

def count(w,m,n,k,r,d):
    b=len(w)
    score=0
    for i in range(m):
        times=[t for t,g in enumerate(w,1) if g==i]
        for j,t in enumerate(times,1):
            l=min(t+d,b)
            active=min(n,w[:l].count(i)+b-l)
            score+=sum(comb(active-j,s)*comb(n-active,k-1-s)
                       for s in range(r-1,k))
    return score

def full(m,n,k,r,d,b):
    worlds=tuple(sum(1<<(i*n+j) for j in a) for i in range(m)
                 for a in combinations(range(n),k))
    @cache
    def go(tested,pending,states):
        if not states:return 0
        if tested.bit_count()==b:
            return sum((x&tested).bit_count()>=r for x in states)
        if len(pending)>d:
            x=pending[0]
            return sum(go(tested,pending[1:],tuple(s for s in states if bool(x&s)==a))
                       for a in (True,False))
        return max(go(tested|bit,pending+(bit,),states)
                   for bit in bits if not bit&tested)
    bits=[1<<i for i in range(m*n)]
    v=go(0,(),worlds)
    go.cache_clear()
    return v

if __name__=='__main__':
    checks=0
    example=None
    for m,n in [(2,2),(2,3),(3,2)]:
        for k in range(1,n+1):
            for r in range(1,k+1):
                for d in range(0,m*n):
                    for b in range(1,m*n+1):
                        best,w=max((count(w,m,n,k,r,d),w) for w in words((n,)*m,b))
                        assert best==full(m,n,k,r,d,b)
                        checks+=1
                        cycle=count(tuple(t%m for t in range(b)),m,n,k,r,d)
                        if cycle<best and example is None:
                            den=m*comb(n,k)
                            example=(m,n,k,r,d,b,w,F(best,den),F(cycle,den))
    print('Delay checks',checks)
    print('First counterexample m,n,k,r,d,B,word,opt,cycle',example)
