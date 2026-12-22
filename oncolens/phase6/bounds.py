"""Worst-case number of distinct immediate perfect tests to see r positives."""
from functools import cache
from itertools import product,combinations,combinations_with_replacement
from math import inf

def budget(n,C,r):
    """State size bounded by product of (n_i+1)(n_i+2)/2."""
    @cache
    def go(x,y):
        if sum(x)>=r:return 0
        allowed=[k for k in C if all(a<=b<=c-d for a,b,c,d in zip(x,k,n,y))]
        if not allowed:return 0
        ans=inf
        for i,s in enumerate(n):
            if x[i]+y[i]==s:continue
            v=tuple(int(i==j) for j in range(len(n)))
            plus=lambda a: tuple(b+c for b,c in zip(a,v))
            ans=min(ans,1+max(go(plus(x),y),go(x,plus(y))))
        return ans
    return go((0,)*len(n),(0,)*len(n))

def known(n,k,r):
    return r+min((sum((s-a)*b for s,a,b in zip(n,k,v)) for v in product([0,1],repeat=len(n))
                  if sum(a*b for a,b in zip(k,v))>=r),default=inf)

def binary(n,k,states,r):
    # Each group has zero or a known positive yield. Worlds are activity masks.
    @cache
    def go(left,possible,t):
        if t<=0 or not possible:return 0
        return min((n[i]-k[i]+max(
            go(left-{i},tuple(a for a in possible if a[i]),t-k[i]),
            1+go(left-{i},tuple(a for a in possible if not a[i]),t)
            if any(not a[i] for a in possible) else 0)
                    for i in left),default=inf)
    return r+go(frozenset(range(len(n))),tuple(states),r)

def brute(n,C,r):
    starts=[sum(n[:i]) for i in range(len(n))]
    worlds=[]
    for k in C:
        for pick in product(*(combinations(range(a,a+b),j) for a,b,j in zip(starts,n,k))):
            worlds.append(sum(1<<i for group in pick for i in group))
    @cache
    def cost(av,states,t):
        if not states or t==0:return 0
        return 1+min((max(cost(av^i,tuple(w for w in states if w&i),t-1),
                          cost(av^i,tuple(w for w in states if not w&i),t))
                      for i in bits if av&i),default=inf)
    bits=[1<<i for i in range(sum(n))]
    z=cost(sum(bits),tuple(worlds),r)
    cost.cache_clear()
    return z

if __name__=='__main__':
    checks=[0]*3
    for m in (2,3):
        for n in combinations_with_replacement(range(1,6),m):
            if sum(n)>7:continue
            allk=list(product(*(range(s+1) for s in n)))
            for k in allk:
                for r in range(1,sum(k)+1):
                    assert known(n,k,r)==budget(n,[k],r)
                    checks[0]+=1
                if min(k)==0:continue
                for h in range(1,m+1):
                    A=[a for a in product([0,1],repeat=m) if sum(a)==h]
                    C=[tuple(x*y for x,y in zip(a,k)) for a in A]
                    for r in range(1,min(map(sum,C))+1):
                        assert binary(n,k,A,r)==budget(n,C,r),(n,k,h,r)
                        checks[1]+=1
            for key in set(tuple(sorted(k)) for k in allk):
                C=[k for k in allk if tuple(sorted(k))==key]
                for r in range(1,sum(key)+1):
                    assert budget(n,C,r)==brute(n,C,r)
                    checks[2]+=1
    print('known, binary, unordered',checks)
    n=(3,5,7)
    for C in [[(1,2,4)],[(1,2,4),(2,1,4),(1,4,2),(2,4,1)],list(k for k in product(range(4),range(6),range(8)) if sum(k)==7)]:
        print(n,len(C),[budget(n,C,r) for r in range(1,8)])
