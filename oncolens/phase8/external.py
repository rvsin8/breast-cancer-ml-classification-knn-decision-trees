"""Run with python external.py [path-to-heart+disease.zip]. No row-level outputs."""
import sys,io,zipfile,hashlib,urllib.request
from pathlib import Path
from math import comb,ceil,log2
from fractions import Fraction as F
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from scipy.stats import binomtest
url='https://archive.ics.uci.edu/static/public/45/heart+disease.zip'
data=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(url,timeout=60).read()
assert hashlib.sha256(data).hexdigest()=='b17cd273da9ce1caa4710fce80227ea454d4dbf9fcbc8e6a9121672751563adc'
z=zipfile.ZipFile(io.BytesIO(data))
def load(site):
    x=np.genfromtxt(z.open('processed.'+site+'.data'),delimiter=',')
    assert x.shape[1]==14 and np.isfinite(x[:,[0,1,2,13]]).all()
    return np.c_[x[:,0:2],x[:,2,None]==np.arange(2,5)],(x[:,13]>0).astype(int)
def joint(n,k,b,c):
    # first by b and second by c. Conditional on number in first c,
    # choose their positions uniformly.
    return sum((F(comb(c,j)*comb(n-c,k-j),comb(n,k))*(1-F(comb(c-b,j),comb(c,j)))
        for j in range(2,min(k,c)+1)),F(0))
def evaluate(name,n,k):
    b,c=ceil(n/10),ceil(n/5)
    v=joint(n,k,b,c)
    assert v==1-F(comb(n-b,k)+b*comb(n-c,k-1),comb(n,k)) if k else v==0
    cost=0 if v>=.95 else float('inf') if not v else .95*log2(.95/float(v))+.05*log2(.05/float(1-v))
    print(name,'N K b c joint bits',n,k,b,c,round(float(v),6),round(cost,6))
x,y=load('cleveland')
model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000)).fit(x,y)
print('train',len(y),y.sum())
for site in ['hungarian','switzerland','va']:
    x,y=load(site)
    s=model.predict_proba(x)[:,1]
    print(site,len(y),y.sum())
    for threshold in [.20,.50]:
        pool=s<threshold
        n,k=int(pool.sum()),int(y[pool].sum())
        if not n: continue
        lo,hi=binomtest(k,n).proportion_ci()
        print('score below',threshold,'mean',round(s[pool].mean(),4),'observed',round(k/n,4),'CI',round(lo,4),round(hi,4))
        for cut in [50,55,60]:
            a=pool & (x[:,0]<cut)
            print('age <',cut,'and rest (events,total)',int(y[a].sum()),int(a.sum()),k-int(y[a].sum()),n-int(a.sum()))
        evaluate(site,n,k)

# Separate marginal deadlines, met using one channel. Four outcome cells.
# The baseline is uniform permutation, valid at every fixed placement.
from itertools import combinations
from scipy.optimize import minimize
from scipy.special import rel_entr
def cells(n,k,b,c):
    d=comb(n,k)
    first=1-F(comb(n-b,k),d)
    second=1-F(comb(n-c,k)+c*comb(n-c,k-1),d) if k else F(0)
    both=joint(n,k,b,c)
    return [1-first-second+both,first-both,second-both,both]
for n in range(2,10):
    for k in range(n+1):
        for c in range(1,n+1):
            for b in range(1,c+1):
                cnt=[0]*4
                for w in combinations(range(n),k):
                    cnt[int(any(i<b for i in w))+2*int(sum(i<c for i in w)>=2)]+=1
                assert [F(i,sum(cnt)) for i in cnt]==cells(n,k,b,c)
print('Four-cell enumeration passed through N=9')
def marginal(n,k,b,c):
    p=np.array(cells(n,k,b,c),float)
    G=np.array([[0.,1.,0.,1.],[0.,0.,1.,1.]])
    a=np.array([.95,.90])
    def val(lam):
        return np.log(p@np.exp(lam@G))-lam@a
    def row(lam):
        q=p*np.exp(lam@G)
        return q/q.sum()
    z=minimize(val,np.zeros(2),jac=lambda l:G@row(l)-a,bounds=[(0.,None)]*2,
               method='L-BFGS-B',options={'gtol':1e-11,'ftol':1e-15})
    q=row(z.x)
    assert z.success and min(G@q-a)>-1e-7 and abs(sum(rel_entr(q,p))+z.fun)<1e-7
    print('Separate 95/90',n,k,b,c,'P',p,'Q',q,'rates',G@q,'bits',-z.fun/np.log(2))
for site in ['hungarian','switzerland','va']:
    x,y=load(site)
    s=model.predict_proba(x)[:,1]
    for t in [.2,.5]:
        sel=s<t
        n,k=int(sel.sum()),int(y[sel].sum())
        b,c=ceil(n/10),ceil(n/5)
        if k<2 or c<2: continue
        ranked=y[sel][np.argsort(-s[sel],kind='stable')]
        print(site,t,'score-order observed counts',ranked[:b].sum(),ranked[:c].sum(),
              'boundary ties',*[bool(sorted(s[sel],reverse=True)[i-1]==sorted(s[sel],reverse=True)[i]) for i in [b,c]])
        marginal(n,k,b,c)

# Published BCSC diagnostic performance table 2007-13, TN and FN pairs.
# All indications includes additional records. Never add it to its subgroups.
for name,tn,k in [('Workup',106509,526),('Followup',48430,338),
                  ('No_or_unknown_lump',67121,364),('Lump',28502,191),
                  ('All',348963,1926)]:
    n=tn+k
    print(name,'both',float(joint(n,k,100,200)))
    marginal(n,k,100,200)

# Exact bounds over all tie resolutions at a fixed prefix.
for site in ['hungarian','switzerland','va']:
    x,y=load(site)
    s=model.predict_proba(x)[:,1]
    for t in [.2,.5]:
        sel=s<t
        n,k=int(sel.sum()),int(y[sel].sum())
        if k<2 or ceil(n/5)<2: continue
        for b in [ceil(n/10),ceil(n/5)]:
            cutoff=sorted(s[sel],reverse=True)[b-1]
            higher=sel & (s>cutoff)
            ties=sel & (s==cutoff)
            base=y[higher].sum()
            slots=b-higher.sum()
            best=min(slots,y[ties].sum())
            worst=max(0,slots-(ties.sum()-y[ties].sum()))
            print('tie range',site,t,b,base+worst,base+best)
