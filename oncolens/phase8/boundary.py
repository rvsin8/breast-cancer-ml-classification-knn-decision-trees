"""Exact feasibility masks for first query and completing in K queries.
Independent LP over attainable payoff vectors. No group-level LP used.
"""
from itertools import combinations,combinations_with_replacement
from math import comb
import numpy as np
from scipy.optimize import linprog
def check(ns,k):
    groups=[range(sum(ns[:i]),sum(ns[:i+1])) for i in range(len(ns))]
    worlds=[set(c) for group in groups for c in combinations(group,k)]
    N,S=sum(ns),len(worlds)
    # Any K-query all-positive branch is a K-set with a designated first query.
    # Include branches with mixed groups, which cannot complete any placement.
    columns=set()
    for c in combinations(range(N),k):
        complete=tuple(int(set(c)==w) for w in worlds)
        for i in c:columns.add(tuple(int(i in w) for w in worlds)+complete)
    a=np.array(sorted(columns),float).T
    m=a.shape[1]
    x=np.c_[-a,np.r_[np.zeros(S),np.ones(S)]]
    for t in (0,.25,.5,.75,1):
        alpha=t*k/N
        z=linprog(np.r_[np.zeros(m),-1.],A_ub=x,b_ub=np.r_[-alpha*np.ones(S),np.zeros(S)],
                  A_eq=[np.r_[np.ones(m),0]],b_eq=[1.],bounds=(0,None),method='highs')
        assert z.success
        C=[comb(n,k) for n in ns]
        expected=min((1-alpha*sum(ns[:r])/k)/sum(C[r:]) for r in range(len(ns)))
        assert abs(-z.fun-expected)<1e-8,(ns,k,t,z.fun,expected)
        if t==1:assert (abs(-z.fun-1/S)<1e-8)==(k==1 or len(set(ns))==1)
    return 5
runs=[check(ns,k) for m in range(2,5) for ns in combinations_with_replacement(range(1,8),m)
      if sum(ns)<=10 for k in range(1,min(ns)+1)]
print('instances',len(runs),'independent LP checks',sum(runs))
