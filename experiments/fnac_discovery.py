"""Aggregate eligibility audit for the published FNAC v3 metadata, not prediction."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
from pathlib import Path
import re
import zipfile

from experiments.repeated_cv import write_results

EXPECTED_SHA256 = "9da36725e3de1f264cecd2624ccb983224690e8c44bdd366f4764fd5cf43d7fc"
RECORD = "https://doi.org/10.5281/zenodo.20763900"
CATEGORIES = {"C1","C2","C3","C4","C5"}


def rows(archive, name):
    with archive.open("metadata/"+name) as f:
        reader=csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig",newline=""))
        if not reader.fieldnames or len(set(reader.fieldnames))!=len(reader.fieldnames):
            raise ValueError("invalid CSV header")
        result=list(reader)
        if any(None in r or any(v is None for v in r.values()) for r in result):
            raise ValueError("ragged CSV")
        return result


def normalized_site(s):
    # Formatting-only normalization. Clinical site identity still requires review.
    return re.sub(r"\s+","",s.casefold())


def audit(path):
    raw=path.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("unexpected metadata archive digest")
    with zipfile.ZipFile(io.BytesIO(raw)) as a:
        patients=rows(a,"patient_metadata.csv")
        slides=rows(a,"slide_metadata.csv")
    p={r["patient_id"]:r for r in patients}
    s={r["slide_number"]:r for r in slides}
    if len(p)!=len(patients) or len(s)!=len(slides) or "" in p or "" in s:
        raise ValueError("invalid unique identifiers")
    if any(r["study_site"].strip()=="" or r["yokohama_category"] not in CATEGORIES for r in patients+slides):
        raise ValueError("invalid site or category")
    if any(r["patient_id"] not in p for r in slides):
        raise ValueError("orphan slide")
    patient_slides=Counter(r["patient_id"] for r in slides)
    if any(patient_slides[k]!=int(r["number_of_wsis"]) for k,r in p.items()):
        raise ValueError("slide count mismatch")
    site_mismatches=sum(normalized_site(r["study_site"])!=normalized_site(p[r["patient_id"]]["study_site"]) for r in slides)
    category_mismatches=sum(r["yokohama_category"]!=p[r["patient_id"]]["yokohama_category"] for r in slides)
    categories=Counter(r["yokohama_category"] for r in patients)
    site_counts=defaultdict(Counter)
    for r in patients:
        site_counts[normalized_site(r["study_site"])][r["yokohama_category"]]+=1
    # Only aggregate counts; no patient IDs, ages, free text or site names output.
    feature_compatible=False  # Published metadata has no WDBC 30-feature acquisition.
    return {"source":RECORD,"license":"CC BY 4.0 (Zenodo v3 record)","metadata_sha256":digest,
            "patients":len(p),"slides":len(s),"patient_categories":dict(sorted(categories.items())),
            "raw_patient_site_strings":len({r["study_site"] for r in patients}),
            "format_normalized_patient_site_strings":len(site_counts),
            "sites_with_both_C2_and_C5":sum(c["C2"]>0 and c["C5"]>0 for c in site_counts.values()),
            "slides_linked_to_patient":len(slides),"slide_site_mismatches_after_format_normalization":site_mismatches,
            "slide_category_mismatches":category_mismatches,
            "C2_C5_patient_count":categories["C2"]+categories["C5"],
            "feature_compatible":feature_compatible,"direct_WDBC_external_validation_eligible":False,
            "boundary":"Metadata categories are cytology labels, not confirmed final clinical diagnosis. Image feature equivalence, reference standard and patient/site identity require independent review. No target image, classifier or outcome evaluation."}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("metadata",type=Path)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    write_results(args.output,audit(args.metadata))
