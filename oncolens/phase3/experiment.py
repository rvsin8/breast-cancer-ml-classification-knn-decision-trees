"""Offline, fixed-budget error review. See README for analysis choices."""
from pathlib import Path
import csv
import hashlib
import numpy as np
from scipy.stats import rankdata
from scipy.spatial.distance import cdist
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

def inputs():
    w=load_breast_cancer()
    yield 'Wisconsin',w.data,(w.target==0).astype(int),None
    path=Path(__file__).with_name('masses.csv')
    assert hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='2ed8bb60a517f631256d218a4885c56ef196d41023c63307ab40d69985be3b4a'
    m=np.genfromtxt(path,delimiter=',',missing_values='?',filling_values=np.nan)[:,1:]
    m=m[np.isfinite(m).all(1)]
    print('German complete cases, malignant',len(m),m[:,-1].sum(),flush=True)
    X=np.column_stack([m[:,0],m[:,1,None]==np.arange(1,5),m[:,2,None]==np.arange(1,6),m[:,3]])
    yield 'Erlangen',X,m[:,-1].astype(int),np.unique(X,axis=0,return_inverse=True)[1]

def predict(X,y,g,seed):
    fold=StratifiedKFold if g is None else StratifiedGroupKFold
    outer=fold(5,shuffle=True,random_state=seed)
    out=np.full((len(y),5),np.nan)
    for tr,te in outer.split(X,y,g):
        assert np.isnan(out[te]).all()
        if g is not None:
            assert not set(g[tr])&set(g[te])
        inner=4 if g is None else list(fold(4,shuffle=True,random_state=seed).split(X[tr],y[tr],g[tr]))
        for j,clf in enumerate([LogisticRegression(max_iter=2000),KNeighborsClassifier(5),DecisionTreeClassifier(random_state=42)]):
            model=CalibratedClassifierCV(make_pipeline(StandardScaler(),clf),cv=inner,method='sigmoid',ensemble=True)
            out[te,j]=model.fit(X[tr],y[tr]).predict_proba(X[te])[:,1]
        scale=StandardScaler().fit(X[tr])
        for k in [0,1]:
            D=cdist(scale.transform(X[te]),scale.transform(X[tr[y[tr]==k]]))
            out[te,k+3]=np.partition(D,4,axis=1)[:,4]
    assert np.isfinite(out).all()
    return out

def rankings(out):
    p=out[:,:3].mean(1)
    neg=p<.5
    b,m=out[:,3:].T
    hybrid=rankdata(p[neg])+rankdata(b[neg])
    yield 'borderline',-abs(p-.5)
    for label,score in [('negative',p),('spread',out[:,:3].std(1)),('distance',b),('ratio',b/(m+1e-12))]:
        yield label,np.where(neg,score,-np.inf)
    h=np.full(len(p),-np.inf)
    h[neg]=hybrid
    yield 'combined',h

def evaluate(name,X,y,g,writer,details):
    for seed in range(30):
        out=predict(X,y,g,seed)
        p=out[:,:3].mean(1)
        neg=p<.5
        fn=neg&(y==1)
        fp=~neg&(y==0)
        deep=fn&(p<.2)
        tie=np.random.default_rng(1000+seed).random(len(y))
        for rule,s in rankings(out):
            order=np.lexsort((tie,-s))
            rank=np.argsort(order)+1
            for pct in [3.5,7,12]:
                n=round(len(y)*pct/100)
                r=rank<=n
                assert r.sum()==n and np.isfinite(s[r]).all()
                if rule!='borderline':
                    assert neg[r].all()
                writer.writerow([name,seed,rule,pct,n,fn.sum(),(fn&~r).sum(),(fp&~r).sum(),deep.sum(),(deep&r).sum(),y[r].sum()])
            if name=='Wisconsin':
                for i in [40,135,297]:
                    details.writerow([i+1,seed,rule,p[i],.5-p[i],out[i,:3].std(),out[i,3],out[i,4],rank[i]])
        if seed==0:
            print(name,'first repeat completed',flush=True)

if __name__=='__main__':
    with open('splits.csv','w') as f,open('traces.csv','w') as t:
        w,d=[csv.writer(file,lineterminator='\n') for file in (f,t)]
        w.writerow('cohort seed rule pct slots initial_FN FN FP initial_deep reviewed_deep malignant_review'.split())
        d.writerow('row seed rule score margin spread benign_distance malignant_distance rank'.split())
        for sample in inputs():
            evaluate(*sample,w,d)
