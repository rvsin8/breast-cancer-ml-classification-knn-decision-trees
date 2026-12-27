import csv
import hashlib
import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from experiments.repeated_cv import (
    evaluate_predictions,
    load_wdbc_csv,
    load_sklearn_wdbc,
    run_experiment,
    main,
    write_results,
)


class CsvInputTests(unittest.TestCase):
    def test_packaged_dataset_has_expected_shape_and_class_counts(self):
        x, y, names, metadata = load_sklearn_wdbc()
        self.assertEqual(x.shape, (569, 30))
        self.assertEqual(len(names), 30)
        self.assertEqual(int(np.sum(y == 0)), 357)
        self.assertEqual(int(np.sum(y == 1)), 212)
        self.assertEqual(metadata["kind"], "scikit-learn packaged dataset")

    def test_maps_labels_and_excludes_identifier_and_empty_column(self):
        content = (
            "id,diagnosis,feature_a,feature_b,Unnamed: 32\n"
            "p1,M,1.5,2.5,\n"
            "p2,B,3.5,4.5,\n"
            "p3,1,5.5,6.5,\n"
            "p4,0,7.5,8.5,\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            path.write_text(content, encoding="utf-8")
            x, y, names, metadata = load_wdbc_csv(path)

        np.testing.assert_array_equal(y, [1, 0, 1, 0])
        np.testing.assert_array_equal(x, [[1.5, 2.5], [3.5, 4.5], [5.5, 6.5], [7.5, 8.5]])
        self.assertEqual(names, ["feature_a", "feature_b"])
        self.assertEqual(len(metadata["sha256_raw_file"]), 64)
        self.assertEqual(len(metadata["sha256_canonical_data"]), 64)

    def test_rejects_missing_feature_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            path.write_text("diagnosis,feature_a\nM,\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid numeric value"):
                load_wdbc_csv(path)

    def test_rejects_ambiguous_csv_structure(self):
        cases = [
            ("diagnosis,a,a\nM,1,2\n", "unique"),
            ("diagnosis,\nM,1\n", "nonempty"),
            ("diagnosis,a\nM,1,2\n", "count mismatch"),
            ("diagnosis,a,b\nM,1\n", "count mismatch"),
            ("diagnosis,a,Unnamed: 32\nM,1,unexpected\n", "ignored column"),
            ("diagnosis,a\n", "no data rows"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            for content, message in cases:
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, message):
                        load_wdbc_csv(path)

    def test_rejects_malformed_quoted_field_and_hashes_parsed_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            path.write_text('diagnosis,a\nM,"1\n', encoding="utf-8")
            with self.assertRaises(csv.Error):
                load_wdbc_csv(path)
            raw = b"\xef\xbb\xbfdiagnosis,a\r\nM,1\r\nB,2\r\n"
            path.write_bytes(raw)
            x, y, names, metadata = load_wdbc_csv(path)
            np.testing.assert_array_equal(x, [[1], [2]])
            np.testing.assert_array_equal(y, [1, 0])
            self.assertEqual(names, ["a"])
            self.assertEqual(metadata["sha256_raw_file"], hashlib.sha256(raw).hexdigest())


class ExperimentInputTests(unittest.TestCase):
    def test_rejects_invalid_api_inputs_before_training(self):
        x = np.arange(24, dtype=float).reshape(12, 2)
        y = np.array([0, 1] * 6)
        default = {"n_splits": 2, "n_repeats": 1, "bootstrap_iterations": 1}
        bad = [
            (x, y[:, None], ["a", "b"], {}, "1-D"),
            (x[:, :0], y, [], {}, "one feature"),
            (x.astype(complex), y, ["a", "b"], {}, "finite"),
            (np.full_like(x, np.inf), y, ["a", "b"], {}, "finite"),
            (x, y.astype(float), ["a", "b"], {}, "integers"),
            (x, y, ["a"], {}, "match columns"),
            (x, y, ["a", "a"], {}, "unique"),
            (x, y, ["a", " "], {}, "nonempty"),
            (x, y, ["a", "b"], {"n_splits": 1}, "n_splits"),
            (x, y, ["a", "b"], {"n_splits": 7}, "Each class"),
            (x, y, ["a", "b"], {"n_repeats": 0}, "n_repeats"),
            (x, y, ["a", "b"], {"bootstrap_iterations": False}, "bootstrap_iterations"),
            (x, y, ["a", "b"], {"seed": -1}, "seed"),
            (x[:8], y[:8], ["a", "b"], {}, "five training rows"),
        ]
        for features, labels, names, updates, message in bad:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    run_experiment(features, labels, names, {}, **(default | updates))


    def test_duplicate_features_with_equal_or_conflicting_labels_fail_closed(self):
        x = np.arange(24, dtype=float).reshape(12, 2)
        y = np.array([0, 1] * 6)
        for other in (1, 2):
            duplicated = x.copy()
            duplicated[other] = duplicated[0]
            with self.subTest(other=other):
                with self.assertRaisesRegex(ValueError, "duplicate feature rows"):
                    run_experiment(duplicated, y, ["a", "b"], {},
                                   n_splits=2, n_repeats=1, bootstrap_iterations=1)

    def test_rejects_stale_dataset_fingerprint(self):
        x = np.arange(24, dtype=float).reshape(12, 2)
        y = np.array([0, 1] * 6)
        with self.assertRaisesRegex(ValueError, "canonical fingerprint"):
            run_experiment(x, y, ["a", "b"], {"sha256_canonical_data": "stale"},
                           n_splits=2, n_repeats=1, bootstrap_iterations=1)


class PredictionMetricTests(unittest.TestCase):
    def test_refuses_invalid_predictions_and_probabilities(self):
        y = np.array([0, 1])
        for pred, probs, message in (
            ([0, 2], [0.1, 0.9], "binary"),
            ([0, 1], [0.1], "aligned"),
            ([0, 1], [np.nan, 0.9], "finite"),
            ([0, 1], [0.1, 1.1], "finite"),
        ):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    evaluate_predictions(y, np.array(pred), np.array(probs))

    def test_rejects_overlap_and_repeated_or_missing_test_folds(self):
        x = np.arange(24, dtype=float).reshape(12, 2)
        y = np.array([0, 1] * 6)
        first = (np.arange(6, 12), np.arange(6))
        second = (np.arange(6), np.arange(6, 12))
        for folds, message in (
            ([(np.arange(5, 11), np.arange(6)), second], "partition"),
            ([first, first], "multiple test folds"),
            ([first], "too few folds"),
            ([first, second, first], "too many folds"),
        ):
            with self.subTest(message=message):
                with patch("experiments.repeated_cv.RepeatedStratifiedKFold") as mocked:
                    mocked.return_value.split.return_value = iter(folds)
                    with self.assertRaisesRegex(RuntimeError, message):
                        run_experiment(x, y, ["a", "b"], {}, n_splits=2,
                                       n_repeats=1, bootstrap_iterations=1)

    def test_confident_false_negative_is_counted_separately(self):
        y = np.array([1, 1, 0, 0])
        pred = np.array([0, 1, 0, 1])
        p_malignant = np.array([0.05, 0.95, 0.05, 0.95])
        result = evaluate_predictions(y, pred, p_malignant)
        self.assertEqual(result["fn"], 1)
        self.assertEqual(result["confident_errors"]["0.8"]["error_count"], 2)
        self.assertEqual(
            result["confident_errors"]["0.8"]["malignant_false_negative_count"], 1
        )
        self.assertEqual(
            result["confident_errors"]["0.8"]["malignant_false_negative_rate"], 0.5
        )

    def test_repeated_cv_produces_out_of_fold_metrics(self):
        rng = np.random.default_rng(42)
        y = np.array([0] * 30 + [1] * 30, dtype=np.int8)
        x = rng.normal(size=(len(y), 4))
        x[:, 0] += y * 1.5
        result = run_experiment(
            x,
            y,
            ["a", "b", "c", "d"],
            {"kind": "unit-test fixture"},
            n_splits=3,
            n_repeats=2,
            seed=42,
            bootstrap_iterations=10,
        )
        self.assertEqual(result["dataset"]["n_rows"], 60)
        self.assertEqual(result["dataset"]["exact_duplicate_feature_rows"], 0)
        self.assertEqual(len(result["dataset"]["sha256_canonical_data"]), 64)
        self.assertEqual(len(result["metrics"]["knn"]["per_repeat"]), 2)
        self.assertEqual(result["protocol"]["verified_fold_count"], 6)
        self.assertIn(
            "malignant_sensitivity",
            result["metrics"]["decision_tree"]["per_repeat"][0],
        )
        self.assertEqual(
            len(
                result["metrics"]["knn"][
                    "repeat_1_oof_stratified_bootstrap_95pct_ci"
                ]["accuracy"]
            ),
            2,
        )

    def test_original_holdout_reproduces_recorded_confusion_matrices(self):
        x, y, _, _ = load_sklearn_wdbc()
        x_train, x_test, y_train, y_test = train_test_split(
            x, y, test_size=0.2, random_state=42, stratify=y
        )
        tree = DecisionTreeClassifier(random_state=42).fit(x_train, y_train)
        scaler = StandardScaler().fit(x_train)
        knn = KNeighborsClassifier(n_neighbors=5).fit(
            scaler.transform(x_train), y_train
        )

        tree_matrix = confusion_matrix(y_test, tree.predict(x_test)).tolist()
        knn_matrix = confusion_matrix(
            y_test, knn.predict(scaler.transform(x_test))
        ).tolist()
        self.assertEqual(tree_matrix, [[68, 4], [4, 38]])
        self.assertEqual(knn_matrix, [[71, 1], [4, 38]])


class ReportOutputTests(unittest.TestCase):
    def test_successful_write_and_failures_preserve_previous_report(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.json"
            write_results(path, {"metric": 0.5})
            self.assertEqual(json.loads(path.read_text()), {"metric": 0.5})
            with self.assertRaises(ValueError):
                write_results(path, {"metric": float("nan")})
            with patch("experiments.repeated_cv.os.replace", side_effect=OSError("disk")):
                with self.assertRaisesRegex(OSError, "disk"):
                    write_results(path, {"metric": 0.6})
            self.assertEqual(json.loads(path.read_text()), {"metric": 0.5})
            self.assertEqual(list(Path(directory).iterdir()), [path])

    def test_numpy_configuration_scalars_serialize_to_strict_json(self):
        x = np.arange(24, dtype=float).reshape(12, 2)
        y = np.array([0, 1] * 6)
        result = run_experiment(x, y, np.array(["a", "b"]), {},
                                n_splits=np.int64(2), n_repeats=np.int64(1),
                                bootstrap_iterations=np.int64(1), seed=np.int64(42))
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False))
                         ["protocol"]["verified_fold_count"], 2)

    def test_cli_cannot_overwrite_input_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.csv"
            path.write_text("diagnosis,a\nM,1\n", encoding="utf-8")
            with patch.object(sys, "argv", ["repeated_cv.py", "--csv", str(path),
                                            "--output", str(path)]):
                with self.assertRaises(SystemExit) as exc:
                    main()
            self.assertEqual(exc.exception.code, 2)
            self.assertEqual(path.read_text(), "diagnosis,a\nM,1\n")


if __name__ == "__main__":
    unittest.main()
