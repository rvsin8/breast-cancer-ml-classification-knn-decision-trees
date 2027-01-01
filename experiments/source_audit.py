"""Audit source record IDs and cross-cohort feature overlap without exporting IDs."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
from pathlib import Path
import numpy as np

from experiments.repeated_cv import load_sklearn_wdbc, write_results


def read(path, width):
    raw = path.read_bytes()
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8")), strict=True))
    if any(len(row) != width or not row[0].strip() for row in rows):
        raise ValueError("invalid row width or identifier")
    if len({row[0] for row in rows}) != len(rows):
        raise ValueError("duplicate source identifiers")
    return rows, hashlib.sha256(raw).hexdigest()


def audit(diagnostic, prognostic):
    d, dh = read(diagnostic, 32)
    p, ph = read(prognostic, 35)
    x, y, _, meta = load_sklearn_wdbc()
    if not all(row[1] in ("B", "M") for row in d):
        raise ValueError("unknown diagnostic labels")
    if not all(row[1] in ("R", "N") for row in p):
        raise ValueError("unknown prognostic labels")
    dx = np.array([row[2:] for row in d], dtype=float)
    dy = np.array([row[1] == "M" for row in d], dtype=int)
    px = np.array([row[3:33] for row in p], dtype=float)
    if not np.isfinite(px).all() or not np.isfinite(dx).all():
        raise ValueError("non-finite features")
    if not np.array_equal(dx, x) or not np.array_equal(dy, y):
        raise ValueError("mirror does not exactly match packaged diagnostic features and labels in order")
    by_vector = {tuple(row): i for i, row in enumerate(dx)}
    if len(by_vector) != len(d):
        raise ValueError("duplicate diagnostic feature vectors")
    hits = [by_vector[tuple(row)] for row in px if tuple(row) in by_vector]
    common_ids = {r[0] for r in d} & {r[0] for r in p}
    return {
        "diagnostic": {"rows": len(d), "unique_source_ids": len({r[0] for r in d}),
                       "exact_packaged_feature_and_label_match_in_order": True,
                       "file_sha256": dh, "packaged_fingerprint": meta["sha256_canonical_data"]},
        "prognostic": {"rows": len(p), "unique_source_ids": len({r[0] for r in p}),
                       "exact_feature_overlap_rows": len(hits), "unique_diagnostic_overlap_rows": len(set(hits)),
                       "overlapping_diagnostic_malignant": int(y[hits].sum()),
                       "source_identifier_overlap": len(common_ids), "file_sha256": ph},
        "scope": "Unique source record identifiers, not verified unique persons; prognostic endpoint is recurrence, not benign/malignant. No patient identifiers exported. Not external validation."
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diagnostic", type=Path)
    parser.add_argument("prognostic", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve() in (args.diagnostic.resolve(), args.prognostic.resolve()):
        parser.error("output cannot overwrite inputs")
    write_results(args.output, audit(args.diagnostic, args.prognostic))
