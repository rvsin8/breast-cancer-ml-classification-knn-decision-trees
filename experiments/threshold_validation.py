"""Research-only threshold study; finite-sample rank tolerance under exchangeability."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
from scipy.stats import binom
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from experiments.repeated_cv import load_sklearn_wdbc, write_results
from experiments.nested_validation import decision_metrics, probability, sensitivity_threshold, score


def conservative_threshold(positive_scores, target=.95, confidence=.95):
    """Largest rank k with P(Bin(n, 1-target) >= k) >= confidence.

    For continuous IID scores conditional on a fixed fitted predictor, the
    kth order statistic bounds lower-tail probability at the stated coverage.
    With ties, classifying scores >= threshold as positive is conservative.
    If no rank qualifies, threshold zero predicts everyone positive.
    """
    p = np.asarray(positive_scores, dtype=float)
    if p.ndim != 1 or not len(p) or not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
        raise ValueError("invalid positive scores")
    if not 0 < target < 1 or not 0 < confidence < 1:
        raise ValueError("invalid target or confidence")
    ranks = np.arange(1, len(p) + 1)
    feasible = ranks[binom.sf(ranks - 1, len(p), 1-target) >= confidence]
    rank = int(feasible[-1]) if len(feasible) else 0
    return {"threshold": float(np.sort(p)[rank-1]) if rank else 0.0,
            "rank": rank, "positive_calibration_count": len(p),
            "tolerance_confidence": float(binom.sf(rank-1, len(p), 1-target)) if rank else 1.0}


def estimator():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=3000, random_state=42))


def run(repeats=10, folds=5, n_boot=200, seed=42):
    if not all(type(v) is int for v in (repeats, folds, n_boot, seed)) or not (1 <= repeats <= 30 and 3 <= folds <= 10 and 1 <= n_boot <= 2000 and 0 <= seed < 2**32-4000):
        raise ValueError("invalid run configuration")
    x, y, _, meta = load_sklearn_wdbc()
    methods = ("fixed_0.5", "empirical_95", "rank_tolerance_95")
    history = []
    with threadpool_limits(limits=1):
        for repeat in range(repeats):
            predictions = {m: np.full(len(y), -1, dtype=int) for m in methods}
            count = np.zeros(len(y), dtype=int)
            thresholds = []
            for f, (tr, te) in enumerate(StratifiedKFold(folds, shuffle=True, random_state=seed+repeat*101).split(x, y)):
                fit, cal = train_test_split(tr, test_size=.4, stratify=y[tr], random_state=seed+repeat*101+f)
                if len(np.unique(np.concatenate([fit,cal,te]))) != len(y):
                    raise RuntimeError("role overlap or incomplete partition")
                model = estimator().fit(x[fit],y[fit])
                calibration = probability(model,x[cal])
                emp = sensitivity_threshold(y[cal],calibration)
                cons = conservative_threshold(calibration[y[cal]==1])
                p = probability(model,x[te])
                for name,t in zip(methods,(.5,emp,cons["threshold"])):
                    predictions[name][te] = p >= t
                count[te] += 1
                thresholds.append({"empirical":emp, **cons})
            if not np.all(count == 1) or any(np.any(p < 0) for p in predictions.values()):
                raise RuntimeError("invalid holdout coverage")
            history.append({"metrics":{name:decision_metrics(y,p) for name,p in predictions.items()}, "thresholds":thresholds})

        # Full estimator refit per stratified bootstrap draw; no in-bag rows
        # appear in the OOB test. Descriptive variability, not a clinical CI.
        rng = np.random.default_rng(seed)
        by_class=[np.flatnonzero(y==c) for c in (0,1)]
        boot=[]
        for _ in range(n_boot):
            training=np.concatenate([rng.choice(ix,len(ix),replace=True) for ix in by_class])
            test=np.setdiff1d(np.arange(len(y)),np.unique(training))
            if len(np.unique(y[test])) != 2:
                raise RuntimeError("OOB test lacks a class")
            p=probability(estimator().fit(x[training],y[training]),x[test])
            s=score(y[test],p)
            boot.append({k:s[k] for k in ("accuracy","malignant_sensitivity","specificity","roc_auc","brier_score")})
    aggregate={m:{k:{"mean":float(np.mean([r["metrics"][m][k] for r in history])),
                       "min":float(np.min([r["metrics"][m][k] for r in history])),
                       "max":float(np.max([r["metrics"][m][k] for r in history]))}
                  for k in ("sensitivity","specificity")} for m in methods}
    for m in methods:
        aggregate[m]["repeats_meeting_empirical_95"]=sum(r["metrics"][m]["sensitivity"]>=.95 for r in history)
    variability={k:{"median":float(np.median([r[k] for r in boot])),
                    "percentile_2.5_97.5":np.quantile([r[k] for r in boot],[.025,.975]).tolist()} for k in boot[0]}
    return {"dataset":meta,"protocol":{"repeats":repeats,"folds":folds,"bootstrap_refits":n_boot,"seed":seed,
            "threshold_model":"fixed standardized logistic regression, 60% fit/40% threshold calibration within each outer train",
            "scope":"internal row-wise; rank tolerance assumes independent exchangeable calibration and future malignant scores; not established here",
            "bootstrap_scope":"stratified in-bag full logistic refits and disjoint OOB evaluation; descriptive percentile spread, not a confidence interval"},
            "threshold_comparison":aggregate,"per_repeat":history,"bootstrap_refit_variability":variability}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--repeats",type=int,default=10)
    p.add_argument("--folds",type=int,default=5)
    p.add_argument("--bootstrap",type=int,default=200)
    a=p.parse_args()
    write_results(a.output,run(a.repeats,a.folds,a.bootstrap))
