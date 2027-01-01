"""Research-only paired low-FNR ranking model comparison on WDBC."""
from __future__ import annotations

import argparse
import hashlib
import math
from pathlib import Path
import platform

import numpy as np
import scipy
from scipy.special import expit
import sklearn
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import SVC
from threadpoolctl import threadpool_limits

from experiments.nested_validation import decision_metrics, probability
from experiments.repeated_cv import load_sklearn_wdbc, write_results
from experiments.threshold_validation import conservative_threshold, estimator

TARGETS = (.95, .97, .99)
CONFIDENCE = .95


def minimum_positives(target, confidence=CONFIDENCE):
    """Minimum exchangeable malignant calibration count to permit rank one."""
    if not 0 < target < 1 or not 0 < confidence < 1:
        raise ValueError("target and confidence must be between zero and one")
    n = math.ceil(math.log1p(-confidence) / math.log(target))
    # Protect exact-integer floating point boundaries.
    while n > 1 and (n-1)*math.log(target) <= math.log1p(-confidence):
        n -= 1
    while n*math.log(target) > math.log1p(-confidence):
        n += 1
    return n


def candidates(seed):
    models = {}
    for c in (.1, 1, 10):
        models[f"logistic_C{c}"] = make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=3000, random_state=seed))
        models[f"log1p_logistic_C{c}"] = make_pipeline(FunctionTransformer(np.log1p), StandardScaler(), LogisticRegression(C=c, max_iter=3000, random_state=seed))
    for c in (1, 10):
        models[f"rbf_svm_C{c}"] = make_pipeline(StandardScaler(), SVC(C=c, gamma="scale", random_state=seed))
    for leaf in (2, 5):
        models[f"forest_leaf{leaf}"] = RandomForestClassifier(n_estimators=200, min_samples_leaf=leaf, random_state=seed, n_jobs=1)
    models["gradient_boost"] = GradientBoostingClassifier(n_estimators=100, max_depth=2, random_state=seed)
    return models


def ranking_score(model, x):
    if hasattr(model, "predict_proba"):
        return probability(model, x)
    if list(model.classes_) != [0, 1]:
        raise ValueError("rank score class order must be benign then malignant")
    p = expit(model.decision_function(x))
    if np.shape(p) != (len(x),) or not np.isfinite(p).all():
        raise ValueError("invalid scores")
    return p


def low_fnr_auc(y, scores):
    # Ranking benign as positive makes ROC false-positive axis malignant FNR.
    return float(roc_auc_score(1-y, 1-scores, max_fpr=.05))


def choose_model(x, y, seed):
    models = candidates(seed)
    folds = list(StratifiedKFold(4, shuffle=True, random_state=seed).split(x, y))
    cv_scores = {}
    for name, model in models.items():
        cv_scores[name] = float(np.mean([
            low_fnr_auc(y[va], ranking_score(clone(model).fit(x[tr], y[tr]), x[va]))
            for tr, va in folds
        ]))
    winner = max(cv_scores, key=cv_scores.get)
    return winner, models[winner].fit(x, y), cv_scores


def run(repeats=10, folds=5, seed=42):
    if any(type(i) is not int for i in (repeats, folds, seed)) or not (1 <= repeats <= 30 and 3 <= folds <= 10 and 0 <= seed < 2**32-4000):
        raise ValueError("invalid configuration")
    x,y,_,meta = load_sklearn_wdbc()
    if np.any(x < 0) or not np.isfinite(x).all() or len(np.unique(x, axis=0)) != len(y):
        raise ValueError("invalid or duplicate features")
    outcomes=[]
    methods=("fixed_logistic","selected_low_fnr")
    with threadpool_limits(limits=1):
        for repeat in range(repeats):
            rs=seed+repeat*101
            preds={m:{str(t):np.full(len(y),-1,dtype=int) for t in TARGETS} for m in methods}
            count=np.zeros(len(y),dtype=int)
            receipts=[]
            for f,(tr,te) in enumerate(StratifiedKFold(folds,shuffle=True,random_state=rs).split(x,y)):
                fit,cal=train_test_split(tr,test_size=.4,stratify=y[tr],random_state=rs+f)
                if not np.array_equal(np.sort(np.concatenate([fit,cal,te])),np.arange(len(y))):
                    raise RuntimeError("partition overlap or omission")
                name,selected,cv=choose_model(x[fit],y[fit],rs+f)
                fixed=estimator().fit(x[fit],y[fit])
                receipt={"selected":name,"selection_cv_partial_auc":cv,"fit_count":len(fit),
                         "calibration_count":len(cal),"test_count":len(te),"thresholds":{}}
                for m,model in zip(methods,(fixed,selected)):
                    ca=ranking_score(model,x[cal])
                    p=ranking_score(model,x[te])
                    receipt["thresholds"][m]={}
                    for t in TARGETS:
                        rule=conservative_threshold(ca[y[cal]==1],target=t,confidence=CONFIDENCE)
                        preds[m][str(t)][te]=p>=rule["threshold"]
                        receipt["thresholds"][m][str(t)]=rule
                count[te]+=1
                receipts.append(receipt)
            if not np.all(count==1) or any(np.any(p<0) for ms in preds.values() for p in ms.values()):
                raise RuntimeError("incomplete OOF prediction")
            outcomes.append({"metrics":{m:{t:decision_metrics(y,p) for t,p in ms.items()}
                                        for m,ms in preds.items()},"folds":receipts})
    summary={}
    for t in TARGETS:
        k=str(t)
        summary[k]={}
        for m in methods:
            rows=[o["metrics"][m][k] for o in outcomes]
            summary[k][m]={"mean_sensitivity":float(np.mean([r["sensitivity"] for r in rows])),
                           "mean_specificity":float(np.mean([r["specificity"] for r in rows])),
                           "false_negatives_by_repeat":[r["false_negatives"] for r in rows],
                           "false_positives_by_repeat":[r["false_positives"] for r in rows],
                           "repeats_meeting_observed_target":sum(r["sensitivity"]>=t for r in rows),
                           "nontrivial_rank_folds":sum(f["thresholds"][m][k]["rank"]>0 for o in outcomes for f in o["folds"])}
        summary[k]["paired_specificity_differences"]=[o["metrics"][methods[1]][k]["specificity"]-o["metrics"][methods[0]][k]["specificity"] for o in outcomes]
        summary[k]["minimum_malignant_calibration_count"]=minimum_positives(t)
    return {"dataset":{**meta,"rows":len(y),"malignant":int(y.sum())},
            "protocol":{"seed":seed,"folds":folds,"repeats":repeats,"confidence":CONFIDENCE,
                        "sha256":hashlib.sha256((Path(__file__).resolve().parents[1]/"protocols/low-fnr-comparison-v1.md").read_bytes()).hexdigest(),
                        "scope":"exploratory internal validation; correlated repeats not independent; not a clinical guarantee"},
            "software":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__,"sklearn":sklearn.__version__},
            "summary":summary,"per_repeat":outcomes}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--repeats",type=int,default=10)
    p.add_argument("--folds",type=int,default=5)
    a=p.parse_args()
    write_results(a.output,run(a.repeats,a.folds))
