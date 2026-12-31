import json
import unittest
from experiments.verify_release import ROOT, direct_check, match


class ArchiveChecks(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((ROOT / 'repeated_cv.json').read_text())

    def test_wrong_label(self):
        self.report['protocol']['positive_class'] = 'benign (1)'
        with self.assertRaises(ValueError):
            direct_check(self.report)

    def test_missing_fold(self):
        self.report['protocol']['verified_fold_count'] -= 1
        with self.assertRaises(ValueError):
            direct_check(self.report)

    def test_changed_false_negatives(self):
        self.report['metrics']['knn']['per_repeat'][0]['fn'] += 1
        with self.assertRaises(ValueError):
            direct_check(self.report)

    def test_invalid_values_and_types(self):
        for value in (float('nan'), float('inf'), False, 0, 1e-8):
            with self.subTest(value=value), self.assertRaises(ValueError):
                match([value], [0.0])
