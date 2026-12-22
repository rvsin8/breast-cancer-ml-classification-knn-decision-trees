"""Literal adaptive trees. Both branches are varied including after failure."""
from functools import lru_cache
from itertools import combinations,combinations_with_replacement
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
@lru_cache(None)
def traces(ids,k):
    if not k:return ((),)
    return tuple((i,l,r) for i in ids for l in traces(tuple(x for x in ids if x!=i),k-1)
                 for r in traces(tuple(x for x in ids if x!=i),k-1))
def play(t,w):
    hits=[]
    while t:
        i,l,r=t
        hits.append(i in w)
        t=r if hits[-1] else l
    return int(hits[0]),int(all(hits))
def run(ns,k):
    worlds=[set(c) for i,n in enumerate(ns) for c in combinations(range(sum(ns[:i]),sum(ns[:i+1])),k)]
    if not worlds:return 0,0
    trees=traces(tuple(range(sum(ns))),k)
    outcomes={tuple(play(t,w) for w in worlds) for t in trees}
    a=np.array(sorted(outcomes),float).transpose(2,1,0).reshape(2*len(worlds),-1)
    m=a.shape[1]
    from math import comb
    ns=tuple(n for n in ns if n>=k)
    for i in range(11):
        alpha=F(i*k,10*sum(ns))
        b=np.r_[-float(alpha)*np.ones(len(worlds)),np.zeros(len(worlds))]
        z=linprog(np.r_[np.zeros(m),-1],A_ub=np.c_[-a,np.r_[np.zeros(len(worlds)),np.ones(len(worlds))]],
                  b_ub=b,A_eq=[np.r_[np.ones(m),0]],b_eq=[1])
        opt=min((1-alpha*sum(ns[:j])/k)/sum(comb(n,k) for n in ns[j:]) for j in range(len(ns)))
        assert z.success and abs(-z.fun-float(opt))<1e-8,(ns,k,i)
    return len(trees),11
if __name__=='__main__':
    tests=[run(ns,k) for n in range(1,7) for m in range(1,n+1)
           for ns in combinations_with_replacement(range(1,n+1),m) if sum(ns)==n
           for k in range(1,min(3,max(ns))+1) if k<3 or n<=5]
    print('instances, tree-instance pairs, LP comparisons',len(tests),*map(sum,zip(*tests)))
