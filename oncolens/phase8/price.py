"""Two groups, sizes 2 and 3, K=2. Cost of both individual optima."""
from math import log2
from itertools import combinations,permutations
from scipy.optimize import brentq
import numpy as np
from scipy.special import rel_entr

def d(x,y):
    return x*log2(x/y)+(1-x)*log2((1-x)/(1-y))

p=brentq(lambda p:d(.4,p)-d(.25,(1-p)/3),.25,.40,xtol=1e-14)
bits=d(.4,p)
groups=[(0,1),(2,3,4)]
worlds=[set(w) for g in groups for w in combinations(g,2)]
plans=[a for g in groups for a in permutations(g,2)]
q=np.array([p/2]*2+[(1-p)/6]*6)
rows=[]
for w in worlds:
    A=np.array([i in w for i,j in plans])
    B=np.array([{i,j}==w for i,j in plans])
    target=.4 if 0 in w else .25
    v=q@B
    r=q*np.where(B,target/v,(1-target)/(1-v))
    assert abs(r.sum()-1)<1e-12 and r@A>=.4-1e-12 and r@B>=.25-1e-12
    assert abs(sum(rel_entr(r,q))/np.log(2)-bits)<1e-12
    rows.append(r)
    print('A, B',round(r@A,10),round(r@B,10))
mix=(p-rows[1][:2].sum())/(.4-rows[1][:2].sum())
prior=np.array([mix]+[(1-mix)/3]*3)
assert min(prior)>0 and max(abs(prior@np.array(rows)-q))<1e-12
print('center mass on first group',p,'capacity bits',bits,'witness prior',prior)
