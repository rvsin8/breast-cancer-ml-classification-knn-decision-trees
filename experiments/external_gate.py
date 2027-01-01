"""Fail-closed external cohort eligibility checks; never treats eligibility as validation."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import numpy as np
from experiments.repeated_cv import load_sklearn_wdbc, write_results
from experiments.source_audit import read

REQUIRED_ATTESTATIONS = ("license_cleared", "feature_equivalence_reviewed",
    "endpoint_equivalence_reviewed", "patient_disjointness_reviewed",
    "site_disjointness_reviewed", "analysis_frozen_before_target_labels")


def assess(target, development, manifest):
    x, y, names, _ = load_sklearn_wdbc()
    d, digest = read(development, 32)
    if not np.array_equal(np.array([r[2:] for r in d],float),x) or not np.array_equal(
        np.array([r[1]=="M" for r in d],int),y
    ) or digest != "d606af411f3e5be8a317a5a8b652b425aaf0ff38ca683d5327ffff94c3695f4a":
        raise ValueError("development source receipt mismatch")
    missing=[k for k in REQUIRED_ATTESTATIONS if manifest.get(k) is not True]
    for key in ("source_url","license","review_record","endpoint_definition","feature_mapping_record","analysis_protocol_sha256"):
        if not isinstance(manifest.get(key),str) or not manifest[key].strip():
            missing.append(key)
    if missing:
        raise ValueError("missing cohort review evidence: " + ", ".join(missing))
    protocol_hash=manifest["analysis_protocol_sha256"]
    if len(protocol_hash)!=64 or any(c not in "0123456789abcdef" for c in protocol_hash):
        raise ValueError("analysis protocol must have a SHA-256 receipt")
    raw=target.read_bytes()
    rows=list(csv.reader(io.StringIO(raw.decode("utf-8-sig")),strict=True))
    expected=["patient_id","site_id","diagnosis",*names]
    if not rows or rows[0]!=expected:
        raise ValueError("external schema mismatch; expected exact ordered feature names")
    data=rows[1:]
    if not data or any(len(r)!=len(expected) or not r[0].strip() or not r[1].strip() for r in data):
        raise ValueError("missing patient/site IDs or malformed rows")
    ids=[r[0].strip() for r in data]
    if len(set(ids))!=len(ids):
        raise ValueError("multiple rows per patient: one-record policy requires resolution before evaluation")
    if set(ids)&{r[0] for r in d}:
        raise ValueError("source identifier overlap; resolve before evaluation")
    labels=[r[2] for r in data]
    if set(labels)!={"B","M"}:
        raise ValueError("external cohort needs both benign and malignant endpoint labels")
    features=np.array([r[3:] for r in data],float)
    if not np.isfinite(features).all():
        raise ValueError("nonfinite features")
    vectors={tuple(v) for v in features}
    if len(vectors)!=len(data) or vectors&{tuple(v) for v in x}:
        raise ValueError("duplicate or development-overlapping feature rows")
    return {"status":"structural_checks_passed_external_evaluation_not_run",
            "rows":len(data),"malignant":labels.count("M"),"benign":labels.count("B"),
            "site_count":len({r[1].strip() for r in data}),
            "target_sha256":hashlib.sha256(raw).hexdigest(),
            "analysis_protocol_sha256":protocol_hash,
            "scope":"Structural checks plus supplied attestations only. No independent verification of attestations or patient identity across sites. No performance or clinical claim."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target",type=Path,required=True)
    p.add_argument("--development",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.output.resolve() in {v.resolve() for v in (a.target,a.development,a.manifest)}:
        p.error("cannot overwrite inputs")
    write_results(a.output,assess(a.target,a.development,json.loads(a.manifest.read_text())))
