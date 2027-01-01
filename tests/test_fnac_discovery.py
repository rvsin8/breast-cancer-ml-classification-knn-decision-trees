import csv
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from experiments.fnac_discovery import audit

class TestFNACDiscovery(unittest.TestCase):
    def test_aggregate_and_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.zip"
            with zipfile.ZipFile(p,"w") as z:
                z.writestr("metadata/patient_metadata.csv",
                    "patient_id,study_site,yokohama_category,number_of_wsis\nSYNTHETIC_A,Site A,C2,1\nSYNTHETIC_B,SiteA,C5,1\n")
                z.writestr("metadata/slide_metadata.csv",
                    "patient_id,study_site,yokohama_category,slide_number\nSYNTHETIC_A,SiteA,C2,S1\nSYNTHETIC_B,Site A,C5,S2\n")
            with self.assertRaises(ValueError):
                audit(p)
            with patch("experiments.fnac_discovery.EXPECTED_SHA256",hashlib.sha256(p.read_bytes()).hexdigest()):
                r=audit(p)
            self.assertEqual(r["C2_C5_patient_count"],2)
            self.assertEqual(r["format_normalized_patient_site_strings"],1)
            self.assertEqual(r["sites_with_both_C2_and_C5"],1)
            self.assertFalse(r["direct_WDBC_external_validation_eligible"])
            self.assertNotIn("SYNTHETIC",str(r))
