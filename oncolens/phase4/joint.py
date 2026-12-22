"""All strictly increasing deadline vectors on small instances, full action DP."""
from functools import lru_cache
from itertools import combinations
from fractions import Fraction
def test(m,n,k):
    N=m*n
    worlds=tuple(sum(1<<(g*n+j-1) for j in subset)
                 for g in range(m) for subset in combinations(range(1,n+1),k))
    times=[tuple(u+(m-1)*(s[0]-1)+g for u in s)
           for g in range(m) for s in combinations(range(1,n+1),k)]
    count=0
    for deadlines in combinations(range(1,N+1),k):
        @lru_cache(None)
        def dp(av,w,h):
            if not w or h==k:return len(w)
            if N-av.bit_count()>=deadlines[h]:return 0
            best=0
            for i in range(N):
                b=1<<i
                if b&av:
                    best=max(best,dp(av^b,tuple(x for x in w if x&b),h+1)
                             +dp(av^b,tuple(x for x in w if not x&b),h))
            return best
        predicted=sum(all(a<=b for a,b in zip(t,deadlines)) for t in times)
        assert dp((1<<N)-1,worlds,0)==predicted
        dp.cache_clear()
        count+=1
    return count
if __name__=='__main__':
    print('Joint deadline checks',sum(test(m,n,k) for m in range(2,5)
         for n in range(1,8//m+1) for k in range(1,n+1)))
