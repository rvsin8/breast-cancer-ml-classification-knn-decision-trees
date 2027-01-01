import tempfile
import csv
import hashlib
from unittest.mock import patch
import unittest
from pathlib import Path
import numpy as np
from experiments.threshold_validation import conservative_threshold,run
from experiments.source_audit import read
from experiments.external_gate import assess, REQUIRED_ATTESTATIONS
from experiments.external_evaluation import evaluate, PROTOCOL
from experiments.repeated_cv import load_sklearn_wdbc


class ValidationTests(unittest.TestCase):
    def test_rank_tolerance_insufficient_calibration(self):
        result=conservative_threshold(np.linspace(.1,.9,58))
        self.assertEqual(result["rank"],0)
        self.assertEqual(result["threshold"],0)
        result=conservative_threshold(np.linspace(.1,.9,59))
        self.assertEqual(result["rank"],1)
        self.assertGreaterEqual(result["tolerance_confidence"],.95)

    def test_invalid_rank_inputs(self):
        for p in ([],[-.1,.3],[.5,np.nan],[[.1,.2]]):
            with self.assertRaises(ValueError):
                conservative_threshold(p)

    def test_ties_are_not_excluded(self):
        p=np.full(100,.7)
        r=conservative_threshold(p)
        self.assertEqual(r["threshold"],.7)
        self.assertTrue(np.all(p>=r["threshold"]))

    def test_source_parser_rejects_duplicate_or_ragged_ids(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test"
            for raw in ("1,M,2\n1,B,3\n","1,M,2\n2,B\n"):
                p.write_text(raw)
                with self.assertRaises(ValueError):
                    read(p,3)

    def test_external_gate_rejects_invalid_development(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"source"
            p.write_text("invalid")
            with self.assertRaises(ValueError):
                assess(p,p,{})

    def test_threshold_smoke(self):
        r=run(repeats=1,folds=3,n_boot=3)
        self.assertEqual(set(r["threshold_comparison"]),{"fixed_0.5","empirical_95","rank_tolerance_95"})
        self.assertEqual(len(r["per_repeat"][0]["thresholds"]),3)
        self.assertEqual(r["protocol"]["bootstrap_refits"],3)


    def test_external_structural_gate_fixture(self):
        # Synthetic unit-test fixture only; never an external study.
        x,y,names,_=load_sklearn_wdbc()
        dev=[[str(i), "M" if label else "B", *map(str,row)] for i,(row,label) in enumerate(zip(x,y))]
        digest="d606af411f3e5be8a317a5a8b652b425aaf0ff38ca683d5327ffff94c3695f4a"
        manifest={key:True for key in REQUIRED_ATTESTATIONS}
        manifest.update({key:"synthetic test fixture" for key in ("source_url","license","review_record","endpoint_definition","feature_mapping_record")})
        manifest["analysis_protocol_sha256"]=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as d, patch("experiments.external_gate.read",return_value=(dev,digest)):
            target=Path(d)/"test.csv"
            rows=[["patient_id","site_id","diagnosis",*names],
                  ["fixture-a","fixture-site","M",*(x[0]+.00001)],
                  ["fixture-b","fixture-site","B",*(x[1]+.00002)]]
            with target.open("w") as f:
                csv.writer(f).writerows(rows)
            with self.assertRaises(ValueError):
                assess(target,target,{})
            self.assertEqual(assess(target,target,manifest)["rows"],2)
            result=evaluate(target,target,manifest)
            self.assertEqual(result["decisions"]["fixed_0.5"]["malignant_count"],1)
            # Exact duplicate source features must be rejected.
            rows[1]=["fixture-a","fixture-site","M",*x[0]]
            with target.open("w") as f:
                csv.writer(f).writerows(rows)
            with self.assertRaises(ValueError):
                assess(target,target,manifest)


if __name__=="__main__":
    unittest.main()
