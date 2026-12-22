"""Patient-independent claims are not made. Units are dataset records."""
import sys, csv
from pathlib import Path
from math import comb
from fractions import Fraction
from collections import Counter
import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
sys.path.insert(0,str(Path('../phase3').resolve()))
from experiment import inputs, predict

def check(group,labels):
    sizes=Counter(group)
    pos=Counter(group[labels==1])
    k=sum(pos.values())
    # Exact conditional upper tail of the maximum category count by polynomial DP
    a=max(pos.values(),default=0)
    d=[1]+[0]*k
    for n in sizes.values():
        d=[sum(d[i-j]*comb(n,j) for j in range(min(a,i+1))) for i in range(k+1)]
    p=1-Fraction(d[k],comb(len(group),k))
    return [len(group),k,len(sizes),len(pos),a,float(p),';'.join(f'{i}={pos[i]}/{sizes[i]}' for i in sorted(sizes))]
if __name__=='__main__':
    raw=np.genfromtxt('../phase3/masses.csv',delimiter=',')
    with open('clustering.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('source target grouping seed records malignant groups occupied peak tail breakdown'.split())
        for cut in [2,3]:
            sub=raw[(raw[:,0]>=1)&(raw[:,0]<=cut)]
            for col,name in [(2,'shape'),(3,'margin'),(4,'density'),(1,'age_decade')]:
                for typ in ['missing_group','complete']:
                    a=sub if typ=='missing_group' else sub[np.isfinite(sub[:,col])]
                    g=np.nan_to_num(a[:,col],nan=-1).astype(int)
                    if col==1:g=g//10
                    w.writerow(['reader',cut,name+'_'+typ,'NA',*check(g,a[:,5])])
        for name,X,y,g in inputs():
            scores=np.array([predict(X,y,g,i)[:,:3].mean(1) for i in range(30)])
            Z=StandardScaler().fit_transform(X)
            for k in (3,4,6):
                lab=KMeans(n_clusters=k,n_init=20,random_state=42).fit_predict(Z)
                for seed,p in enumerate(scores):
                    for cut in [.2,.5]:
                        mask=p<cut
                        w.writerow([name,cut,'kmeans'+str(k),seed,*check(lab[mask],y[mask])])
            # Sensitivity analysis. PC1 quartiles inside each eligible batch.
            pc=PCA(n_components=1,svd_solver='full').fit(Z).transform(Z)[:,0].round(10)
            tie=np.random.default_rng(21).random(len(pc))
            for seed,p in enumerate(scores):
                for cut in [.2,.5]:
                    mask=p<cut
                    order=np.lexsort((tie[mask],pc[mask]))
                    quartile=np.argsort(order)*4//len(order)
                    w.writerow([name,cut,'pc_quartile',seed,*check(quartile,y[mask])])
