"""Cross-check joint information cost by an independent full policy calculation.
Small synthetic example. Optimize information radius via joint convex
optimization over channel rows and center. Distinct rows use all attainable
monotone Pareto outcomes. No theorem value used for initialization.
"""
from itertools import combinations, product
from math import log2
import numpy as np
from scipy.optimize import minimize
from scipy.special import rel_entr

def test():
    # Two groups of three, two marked records, budget two.
    worlds=[set(s) for i in (0,3) for s in combinations(range(i,i+3),2)]
    policies=[]
    for x,y,z in product(range(6),repeat=3):
        if x in (y,z): continue
        policies.append(tuple(int(x in w)+int((y if x in w else z) in w) for w in worlds))
    policies=set(policies)
    H=np.array(sorted(p for p in policies if not any(
        all(x<=y for x,y in zip(p,q)) and p!=q for q in policies))).T
    # With 2 groups of 3 and 2 positives: first miss then second in the
    # inactive group means no success. Actual P computed from order stats.
    from info import law
    w,v=float(law(2,3,2,2,2)),float(law(2,3,2,1,2))
    P=np.array([1-v,v-w,w])
    Q=np.array([0.08,0.52,0.40])
    assert np.all(np.diff(Q/P)>0)
    ref=sum(rel_entr(Q,P))/np.log(2)
    m,n=H.shape
    def unpack(x):
        return x[:m*n].reshape(m,n),x[m*n:-1],x[-1]
    def ge(x):
        R,c,t=unpack(x)
        return np.r_[t-rel_entr(R,c).sum(1)/np.log(2),
                     (R*(H>=1)).sum(1)-.92,(R*(H==2)).sum(1)-.40]
    def eq(x):
        R,c,_=unpack(x)
        return np.r_[R.sum(1)-1,c.sum()-1]
    z=minimize(lambda x:x[-1],np.r_[np.ones((m+1)*n)/n,2.],
               bounds=[(1e-10,1.)]*((m+1)*n)+[(0,None)],
               constraints=[dict(type='eq',fun=eq),dict(type='ineq',fun=ge)],
               method='SLSQP',options={'ftol':1e-10,'maxiter':500})
    print('Worlds, distinct policies, undominated',m,len(policies),n)
    print('Projected bits, numerical bits',ref,z.fun)
    assert z.success and abs(z.fun-ref)<1e-6 and ge(z.x).min()>-1e-6 and abs(eq(z.x)).max()<1e-6
if __name__=='__main__':test()
