from functools import lru_cache
from itertools import product,combinations
from fractions import Fraction as F
def run(ns,ks,targets):
    @lru_cache(None)
    def rec(n,k,hits):
        t=sum(ns)-sum(n)
        if t==max(d for r,d in targets):
            return sum(hits[d-1]>=r for r,d in targets)
        scores=[]
        for i,x in enumerate(n):
            if x==0:continue
            l=list(n);l[i]-=1
            s=F(0)
            for y,p in enumerate((x-k[i],k[i])):
                if p:
                    q=list(k);q[i]-=y
                    s+=F(p,x)*rec(tuple(l),tuple(q),hits+(sum(ks)-sum(q),))
            scores.append(s)
        return max(scores)
    return rec(ns,ks,())
if __name__=='__main__':
 for N in range(4,12):
    for a in range(1,N//2+1):
        ns=(a,N-a)
        for ks in product(*(range(1,n+1) for n in ns)):
            goals=[(r,d) for r in range(1,sum(ks)+1) for d in range(r,N-sum(ks)+r)]
            vals={g:run(ns,ks,[g]) for g in goals}
            for i,j in combinations(goals,2):
                v=run(ns,ks,[i,j])
                if v<vals[i]+vals[j]:
                    print(ns,ks,i,vals[i],j,vals[j],'best sum',v);quit()
