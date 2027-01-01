"""Evaluate a governed, independent cohort using the frozen research protocol."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
from sklearn.model_selection import train_test_split
from experiments.external_gate import assess
from experiments.nested_validation import decision_metrics, probability, score
from experiments.repeated_cv import load_sklearn_wdbc, write_results
from experiments.threshold_validation import conservative_threshold, estimator

PROTOCOL=Path(__file__).resolve().parents[1]/"protocols/external-validation-v1.md"


def exact_interval(success,total):
    ci=binomtest(success,total).proportion_ci(confidence_level=.95,method="exact")
    return [float(ci.low),float(ci.high)]


def evaluate(target,development,manifest):
    protocol_hash=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
    if manifest.get("analysis_protocol_sha256")!=protocol_hash:
        raise ValueError("manifest does not refer to this frozen protocol")
    gate=assess(target,development,manifest)
    # Re-read the target and verify byte receipt before scoring.
    raw=target.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=gate["target_sha256"]:
        raise ValueError("target changed after eligibility check")
    data=list(csv.reader(io.StringIO(raw.decode("utf-8-sig")),strict=True))[1:]
    xt=np.array([r[3:] for r in data],float)
    yt=np.array([r[2]=="M" for r in data],int)
    x,y,_,_=load_sklearn_wdbc()
    fit,cal=train_test_split(np.arange(len(y)),test_size=.4,stratify=y,random_state=42)
    model=estimator().fit(x[fit],y[fit])
    threshold=conservative_threshold(probability(model,x[cal])[y[cal]==1])
    p=probability(model,xt)
    decisions={}
    for name,t in (("fixed_0.5",.5),("rank_tolerance_95",threshold["threshold"])):
        m=decision_metrics(yt,p>=t)
        n,b=m["malignant_count"],m["benign_count"]
        m["sensitivity_exact_95_interval"]=exact_interval(n-m["false_negatives"],n)
        m["specificity_exact_95_interval"]=exact_interval(b-m["false_positives"],b)
        m["observed_sensitivity_target_met"]=m["sensitivity"]>=.95
        m["sensitivity_lower_bound_target_met"]=m["sensitivity_exact_95_interval"][0]>=.95
        decisions[name]=m
    return {"eligibility":gate,"threshold":threshold,"decisions":decisions,
            "score_metrics_at_0.5":score(yt,p),
            "scope":"research only; depends on supplied cohort governance; exact intervals assume independent patient records; no deployment claim"}


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    for name in ("target","development","manifest","output"):
        a.add_argument("--"+name,type=Path,required=True)
    p=a.parse_args()
    if p.output.resolve() in {v.resolve() for v in (p.target,p.development,p.manifest,PROTOCOL)}:
        a.error("cannot overwrite inputs")
    if p.output.exists():
        a.error("refusing existing report; preserve first evaluation")
    write_results(p.output,evaluate(p.target,p.development,json.loads(p.manifest.read_text())))
