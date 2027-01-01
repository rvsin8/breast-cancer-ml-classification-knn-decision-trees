import unittest

import numpy as np

from experiments.nested_validation import (
    MODELS, decision_metrics, paired_interval, run, selective_metrics,
    sensitivity_threshold, split_roles,
)


class NestedProtocolTests(unittest.TestCase):
    def test_training_roles_are_disjoint_and_complete(self):
        y = np.tile([0, 1], 100)
        tr = np.arange(160)
        roles = split_roles(y, tr, 42)
        self.assertEqual([len(r) for r in roles], [96, 32, 32])
        self.assertEqual(len(set(np.concatenate(roles))), len(tr))
        self.assertEqual(set(np.concatenate(roles)), set(tr))
        self.assertTrue(all(set(y[r]) == {0, 1} for r in roles))

    def test_threshold_is_largest_feasible_with_ties(self):
        y = np.array([1, 1, 1, 1, 0, 0])
        p = np.array([.9, .8, .8, .1, .5, .6])
        t = sensitivity_threshold(y, p, .75)
        self.assertEqual(t, .8)
        self.assertEqual(decision_metrics(y, p >= t)["sensitivity"], .75)
        with self.assertRaises(ValueError):
            sensitivity_threshold(np.zeros(2), np.array([.1, .2]))

    def test_selective_malignant_denominator(self):
        y = np.array([1, 1, 1, 0])
        p = np.array([.95, .08, .51, .03])
        r = selective_metrics(y, p, .9)
        self.assertEqual(r["accepted_malignant"], 2)
        self.assertEqual(r["malignant_selective_risk"], .5)
        self.assertAlmostEqual(r["malignant_coverage"], 2/3)
        self.assertIsNone(selective_metrics(y, np.full(4, .5), .9)["malignant_selective_risk"])

    def test_paired_identical_scores(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([.1, .8, .6, .3])
        r = paired_interval(y, p, p, 0, iterations=20)
        self.assertEqual(r["brier_improvement"], [0, 0])
        self.assertEqual(r["sensitivity_difference"], [0, 0])

    def test_invalid_configuration(self):
        for args in [(0, 5), (1, 2), (True, 5), (1, 11)]:
            with self.assertRaises(ValueError):
                run(*args)

    def test_nested_smoke(self):
        r = run(repeats=1, folds=3)
        self.assertEqual(set(r["summary"]), set(MODELS))
        self.assertEqual(r["dataset"]["rows"], 569)
        row = r["repeats"][0]
        self.assertEqual(len(row["thresholds"]), 3)
        self.assertEqual(row["threshold_decisions"]["malignant_count"], 212)
        self.assertTrue(all(m["n"] == 569 for m in row["models"].values()))
        self.assertEqual(len(row["stress"]), 3)
        self.assertTrue(all(0 <= t <= 1 for t in row["thresholds"]))


if __name__ == "__main__":
    unittest.main()
