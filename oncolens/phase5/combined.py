"""Small joint game. Certify mixed strategies by exact rational bounds."""
from fractions import Fraction as F
from itertools import product,combinations
from math import comb
import numpy as np
from scipy.optimize import linprog

sizes=(2,3,4)
states=list(combinations(range(3),2))
sens,fp=F(3,4),F(1,8)
# first two actions, then choice after negative or positive first signal
def payoff(policy,state):
    def rec(count,rem,t,h,first):
        if t==3:return F(h>=2)
        g=policy[t if t<2 else 2+first]
        p=F(rem[g],sizes[g]-count[g])
        val=F(0)
        for x in (0,1):
            if (x and not p) or (not x and p==1):continue
            a,b=list(count),list(rem)
            a[g]+=1
            b[g]-=x
            prob=sens if x else fp
            for z in (0,1):
                val+=(p if x else 1-p)*(prob if z else 1-prob)*rec(a,b,t+1,h+x*z,z if t==0 else first)
        return val
    return rec([0]*3,[2*int(i in state) for i in range(3)],0,0,0)

def solve(adaptive):
    policies=[p for p in product(range(3),repeat=4) if (adaptive or p[2]==p[3])
              and all((p[:2]+(j,)).count(0)<=2 for j in p[2:])]
    A=[[payoff(p,h) for h in states] for p in policies]
    m=len(A)
    opt=linprog([0]*m+[-1],A_ub=np.c_[-np.array(A,float).T,np.ones(3)],
                b_ub=np.zeros(3),A_eq=[[1]*m+[0]],b_eq=[1])
    assert opt.success
    x=[F(float(v)).limit_denominator(10**7) for v in opt.x[:-1]]
    y=[F(float(-v)).limit_denominator(10**7) for v in opt.ineqlin.marginals]
    assert sum(x)==sum(y)==1 and min(x+y)>=0
    lo=min(sum(a*b for a,b in zip(x,col)) for col in zip(*A))
    hi=max(sum(a*b for a,b in zip(y,row)) for row in A)
    assert lo==hi
    print('Adaptive' if adaptive else 'Batch',len(A),'pure policies, value',lo,float(lo))
    for p,w in zip(policies,x):
        if w:print(' ',p,w)
    print('Dual over',states,*y)

if __name__=='__main__':
    solve(False)
    solve(True)
