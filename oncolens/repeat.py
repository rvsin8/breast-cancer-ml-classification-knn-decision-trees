"""Run from oncolens with BLAS and OMP thread counts set to one."""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.svm import SVC
import csv

data = load_breast_cancer()
X, y = data.data, (data.target_names[data.target] == 'malignant').astype(int)
models = [LogisticRegression(max_iter=2000), KNeighborsClassifier(5),
          DecisionTreeClassifier(random_state=42), SVC(), ExtraTreesClassifier(n_estimators=50,random_state=42)]
def run(seed):
    scores = np.full((len(y), len(models)), np.nan)
    for train,test in StratifiedKFold(5, shuffle=True, random_state=seed).split(X,y):
        assert np.isnan(scores[test]).all()
        for j, model in enumerate(models):
            classifier = CalibratedClassifierCV(make_pipeline(StandardScaler(), model),
                                                cv=4, method='sigmoid', ensemble=True)
            classifier.fit(X[train], y[train])
            scores[test,j] = classifier.predict_proba(X[test])[:,1]
    assert np.isfinite(scores).all()
    return scores

if __name__=='__main__':
    a=np.array([run(seed) for seed in [42,*range(30)]])
    np.save('runs.npy',a)
    misses=(a[:,:,:3]<.5).all(axis=2)&(y==1)
    assert list(np.flatnonzero(misses[0])+1)==[41,74,136,206,256,264,298,515]
    z=a[1:]
    with open('cases.csv','w') as f:
        writer=csv.writer(f,lineterminator=chr(10))
        writer.writerow(['row','original','shared3','shared5','logit','knn','tree','svc','extra','mean_radius','mean_texture','mean_concavity','mean_concave_points'])
        for i in np.where(misses.any(axis=0))[0]:
            writer.writerow([i+1,int(misses[0,i]),misses[1:,i].sum(),(z[:,i]<.5).all(axis=1).sum(),*(z[:,i]<.5).sum(axis=0),*X[i,[0,1,6,7]]])
    print('Medians original eight, remaining malignant, benign')
    for mask in [misses[0],(y==1)&~misses[0],y==0]:
        print(np.median(X[mask][:,[0,1,6,7]],axis=0))
    print('Shared per split',misses[1:].sum(axis=1))
    with open('budgets.csv','w') as f:
        writer=csv.writer(f,lineterminator=chr(10))
        writer.writerow(['model','budget','policy','median_FN','min_FN','max_FN','median_FP','median_deferred_malignant','median_original_eight_still_missed'])
        for name,P in [('average',z[:,:,:3].mean(axis=2)),('logistic',z[:,:,0])]:
            for n in [0,20,39,69]:
                for policy in ['symmetric','benign-first']:
                    results=[]
                    for p in P:
                        order=np.argsort(abs(p-.5) if policy=='symmetric' else np.where(p<.5,.5-p,np.inf),kind='stable')
                        assert (p<.5).sum()>=n
                        review=np.zeros(len(y),bool)
                        review[order[:n]]=True
                        fn=(p<.5)&(y==1)&~review
                        fp=(p>=.5)&(y==0)&~review
                        results.append([fn.sum(),fp.sum(),y[review].sum(),(fn&misses[0]).sum()])
                    v=np.array(results)
                    writer.writerow([name,n,policy,np.median(v[:,0]),v[:,0].min(),v[:,0].max(),*np.median(v[:,1:],axis=0)])
    with open('persistent.csv','w') as f:
        writer=csv.writer(f,lineterminator=chr(10))
        writer.writerow(['row','model','min_score','median_score','max_score','either_side_39','benign_only_39','either_side_69','benign_only_69'])
        for i in np.flatnonzero((z<.5).all(axis=(0,2))&(y==1)):
            for name,P in [('average',z[:,:,:3].mean(axis=2)),('logistic',z[:,:,0])]:
                counts=[]
                for n in [39,69]:
                    for d in [abs(P-.5),np.where(P<.5,.5-P,np.inf)]:
                        counts.append((np.argsort(d,axis=1,kind='stable')[:,:n]==i).sum())
                writer.writerow([i+1,name,*np.percentile(P[:,i],[0,50,100]),*counts])
