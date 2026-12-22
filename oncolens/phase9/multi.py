"""Independent LP over adaptive outcome vectors and a compact group LP."""
from itertools import combinations,product,combinations_with_replacement
from math import comb,prod
from functools import lru_cache
import numpy as np
from scipy.optimize import linprog
def solve(A,B,alpha):
    m=A.shape[1]
    r=linprog(np.r_[np.zeros(m),-1.],A_ub=np.block([[-A,np.zeros((len(A),1))],[-B,np.ones((len(B),1))]]),
        b_ub=np.r_[-alpha*np.ones(len(A)),np.zeros(len(B))],A_eq=[np.r_[np.ones(m),0]],b_eq=[1])
    assert r.success,r.message
    return -r.fun
def block(ns,cs):
    # variables are the directed masses indexed by (type, first group)
    cols=[(c,g) for c in cs for g,x in enumerate(c) if x]
    return (np.array([[h[g]/ns[g] for c,g in cols] for h in cs]),
            np.array([[int(h==c)/prod(comb(n,k) for n,k in zip(ns,h)) for c,g in cols] for h in cs]))
def alltypes(ns,k):
    return [v for v in product(*(range(n+1) for n in ns)) if sum(v)==k]
def worlds(ns,cs):
    return [sum(1<<i for part in parts for i in part) for c in cs for parts in product(*[
        combinations(range(sum(ns[:i]),sum(ns[:i+1])),x) for i,x in enumerate(c)])]
def direct(n,k,ws):
    # Enumerate every first query and every continuation on the success path.
    cols=[(i,sum(1<<v for v in s)) for s in combinations(range(n),k) for i in s]
    return (np.array([[float(w>>i&1) for i,s in cols] for w in ws]),
            np.array([[float(w==s) for i,s in cols] for w in ws]))
def dual(ns,cs,beta):
    G=np.array([[x/n for x,n in zip(c,ns)] for c in cs])
    masses=np.array([prod(comb(n,k) for n,k in zip(ns,c)) for c in cs])
    t=len(cs)
    # Minimize over the type opponent, with one epigraph variable per maximum.
    constraints=[]
    for j,c in enumerate([ns]+cs):
        for i,x in enumerate(c):
            if x:
                row=np.zeros(2*t+1);row[:t]=G[:,i];row[t+j]=-1
                constraints.append(row)
    r=linprog(np.r_[np.zeros(t),max(0,1-beta*masses.sum()),beta*masses],
              A_ub=constraints,b_ub=np.zeros(len(constraints)),
              A_eq=[np.r_[np.ones(t),np.zeros(t+1)]],b_eq=[1])
    assert r.success
    return r.fun
def check():
    cnt=runs=0
    for ns in [(2,2),(2,3),(1,2,2),(2,2,2),(2,3,3),(1,2,3,4)]:
        for k in range(2,min(5,sum(ns))):
            types=alltypes(ns,k)
            families=[types]+[[c] for c in types]+[list(s) for s in combinations(types,2)]
            for cs in families:
                if not any(sum(x>0 for x in c)>=2 for c in cs):continue
                A,B=block(ns,cs)
                X,Y=direct(sum(ns),k,worlds(ns,cs))
                a=solve(B,A,0)
                assert abs(a-solve(Y,X,0))<1e-8
                for rate in (0,.5,.9,1):
                    assert abs(solve(A,B,a*rate)-solve(X,Y,a*rate))<1e-8
                    runs+=1
                for frac in [0,.5,1]:
                    beta=frac/sum(prod(comb(n,k) for n,k in zip(ns,c)) for c in cs)
                    assert abs(dual(ns,cs,beta)-solve(Y,X,beta))<1e-8
                cnt+=1
    print('families',cnt,'primal checks',runs,'dual checks',cnt*3)
if __name__=='__main__':check()
