"""Rebuild the offline audit from scikit-learn's bundled WDBC data."""
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import roc_auc_score, brier_score_loss

root = Path(__file__).resolve().parent
data = load_breast_cancer()
X, y = data.data, (data.target_names[data.target] == 'malignant').astype(int)
assert (X.shape, y.sum()) == ((569, 30), 212)
models = [LogisticRegression(max_iter=2000), KNeighborsClassifier(5),
          DecisionTreeClassifier(random_state=42)]
scores = np.full((len(y), 3), np.nan)
folds = np.zeros(len(y), int)
for k, (train, test) in enumerate(StratifiedKFold(5, shuffle=True, random_state=42).split(X,y),1):
    assert not folds[test].any() and not set(test).intersection(train)
    folds[test] = k
    for j, model in enumerate(models):
        classifier = CalibratedClassifierCV(make_pipeline(StandardScaler(), model),
                                             cv=4, method='sigmoid', ensemble=True)
        classifier.fit(X[train], y[train])
        scores[test,j] = classifier.predict_proba(X[test])[:,1]
assert folds.all() and ((scores >= 0) & (scores <= 1)).all()
p = scores.mean(axis=1)
for name, s in zip(['Logistic','KNN','Tree','Mean'], [*scores.T,p]):
    print(name, 'FN FP AUC Brier',sum((s<.5)&(y==1)),sum((s>=.5)&(y==0)),
          round(roc_auc_score(y,s),4),round(brier_score_loss(y,s),4))
for width in [0,.1,.2,.3,.4]:
    review = (p>=.5-width)&(p<.5+width)
    print(width, 'review, malignant reviewed, remaining FN, FP', review.sum(),
          y[review].sum(),sum((p<.5-width)&(y==1)),sum((p>=.5+width)&(y==0)))
print('All three missed', np.where((scores<.5).all(axis=1)&(y==1))[0]+1)
records = [[i+1,int(y[i]),*scores[i],*X[i,[0,1,6,7]],int(folds[i])] for i in range(len(y))]
html = (root/'template.html').read_text().replace('__DATA__',json.dumps(records,separators=(',',':')))
(root/'OncoLens.html').write_text(html)
