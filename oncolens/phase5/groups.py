"""Independent full-information-tree checks for the certainty threshold."""
from itertools import combinations, combinations_with_replacement, product
from functools import cache

def threshold(sizes,h,k,r):
    c=len(sizes)-h
    q=(r+k-1)//k
    return r+c+sum(n-k for n in sorted(sizes)[:c+q])

def brute(sizes,h,k):
    bounds=[sum(sizes[:i]) for i in range(len(sizes)+1)]
    options=[[sum(1<<j for j in sel) for sel in combinations(range(a,b),k)]
             for a,b in zip(bounds,bounds[1:])]
    worlds=tuple(sum(x) for active in combinations(options,h) for x in product(*active))
    @cache
    def cost(remaining,states,r):
        if not states or not r:
            return 0
        return 1+min(max(cost(remaining^b,tuple(w for w in states if w&b),r-1),
                         cost(remaining^b,tuple(w for w in states if not w&b),r))
                     for b in bits if b&remaining)
    bits=[1<<j for j in range(sum(sizes))]
    for r in range(1,h*k+1):
        assert cost((1<<sum(sizes))-1,worlds,r)==threshold(sizes,h,k,r),(sizes,h,k,r)
    cost.cache_clear()
    return h*k

if __name__=='__main__':
    print('Threshold checks',sum(brute(s,h,k) for m in range(2,5)
          for s in combinations_with_replacement(range(1,8),m) if sum(s)<=9
          for h in range(1,m+1) for k in range(1,min(s)+1)))
