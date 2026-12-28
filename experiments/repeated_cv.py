#!/usr/bin/env python3
"""Reproduce the WDBC classifiers with repeated, stratified cross-validation."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import sklearn
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


CONFIDENCE_THRESHOLDS = (0.8, 0.9)
SUMMARY_METRICS = (
    "accuracy",
    "malignant_precision",
    "malignant_sensitivity",
    "specificity",
    "malignant_f1",
    "roc_auc",
    "pr_auc",
    "brier_score",
    "top_label_ece",
    "false_negative_rate",
    "confident_error_rate_at_0.8",
    "high_confidence_false_negative_rate_at_0.8",
    "confident_error_rate_at_0.9",
    "high_confidence_false_negative_rate_at_0.9",
)


def _fingerprint(features: np.ndarray, labels: np.ndarray, names: list[str]) -> str:
    digest = hashlib.sha256()
    digest.update(json.dumps(names, separators=(",", ":")).encode("utf-8"))
    digest.update(np.asarray(features, dtype="<f8").tobytes(order="C"))
    digest.update(np.asarray(labels, dtype="u1").tobytes(order="C"))
    return digest.hexdigest()


def load_wdbc_csv(path: Path) -> tuple[np.ndarray, np.ndarray, list[str], dict[str, Any]]:
    """Load the notebook's CSV schema without silently coercing bad/missing cells."""
    raw = path.read_bytes()
    # Parse the exact bytes whose receipt is recorded below.
    with io.StringIO(raw.decode("utf-8-sig"), newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames is None or "diagnosis" not in reader.fieldnames:
            raise ValueError("CSV must have a 'diagnosis' column")
        if any(not name.strip() for name in reader.fieldnames):
            raise ValueError("CSV field names must be nonempty")
        if len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("CSV field names must be unique")
        feature_names = [
            name for name in reader.fieldnames
            if name not in {"id", "diagnosis", "Unnamed: 32"}
        ]
        if not feature_names:
            raise ValueError("CSV has no feature columns after removing id/target")

        features: list[list[float]] = []
        labels: list[int] = []
        for row in reader:
            line_number = reader.line_num
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV field count mismatch on line {line_number}")
            if (row.get("Unnamed: 32") or "").strip():
                raise ValueError(f"Unexpected data in ignored column on line {line_number}")
            raw_label = (row.get("diagnosis") or "").strip()
            label_map = {"M": 1, "B": 0, "1": 1, "0": 0}
            if raw_label not in label_map:
                raise ValueError(
                    f"Invalid diagnosis {raw_label!r} on CSV line {line_number}"
                )
            values: list[float] = []
            for name in feature_names:
                raw_value = (row.get(name) or "").strip()
                try:
                    value = float(raw_value)
                except ValueError as exc:
                    raise ValueError(
                        f"Invalid numeric value for {name!r} on CSV line "
                        f"{line_number}: {raw_value!r}"
                    ) from exc
                if not math.isfinite(value):
                    raise ValueError(
                        f"Non-finite value for {name!r} on CSV line {line_number}"
                    )
                values.append(value)
            features.append(values)
            labels.append(label_map[raw_label])

    if not features:
        raise ValueError("CSV has no data rows")
    x = np.asarray(features, dtype=np.float64)
    y = np.asarray(labels, dtype=np.int8)
    metadata = {
        "kind": "csv",
        "path": str(path),
        "sha256_raw_file": hashlib.sha256(raw).hexdigest(),
        "sha256_canonical_data": _fingerprint(x, y, feature_names),
    }
    return x, y, feature_names, metadata


def load_sklearn_wdbc() -> tuple[np.ndarray, np.ndarray, list[str], dict[str, Any]]:
    """Load scikit-learn's packaged copy of the Wisconsin Diagnostic dataset."""
    dataset = load_breast_cancer()
    x = np.asarray(dataset.data, dtype=np.float64)
    # scikit-learn encodes malignant as 0 and benign as 1; project convention is
    # malignant=1, benign=0.
    y = (np.asarray(dataset.target) == 0).astype(np.int8)
    names = [str(name) for name in dataset.feature_names]
    return x, y, names, {
        "kind": "scikit-learn packaged dataset",
        "loader": "sklearn.datasets.load_breast_cancer",
        "sklearn_version": sklearn.__version__,
        "sha256_canonical_data": _fingerprint(x, y, names),
    }


def top_label_ece(
    y_true: np.ndarray, y_pred: np.ndarray, probability_malignant: np.ndarray,
    n_bins: int = 10,
) -> float:
    confidence = np.maximum(probability_malignant, 1.0 - probability_malignant)
    correct = (y_pred == y_true).astype(np.float64)
    ece = 0.0
    for bin_index in range(n_bins):
        lower = bin_index / n_bins
        upper = (bin_index + 1) / n_bins
        if bin_index == n_bins - 1:
            selected = (confidence >= lower) & (confidence <= upper)
        else:
            selected = (confidence >= lower) & (confidence < upper)
        if np.any(selected):
            ece += float(np.mean(selected)) * abs(
                float(np.mean(correct[selected])) - float(np.mean(confidence[selected]))
            )
    return ece


def evaluate_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    probability_malignant: np.ndarray,
) -> dict[str, Any]:
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    probability_malignant = np.asarray(probability_malignant)
    if (y_true.ndim != 1 or y_pred.shape != y_true.shape
            or probability_malignant.shape != y_true.shape
            or set(np.unique(y_true).tolist()) != {0, 1}
            or not np.all(np.isin(y_pred, [0, 1]))):
        raise ValueError("Metrics require aligned binary predictions and both classes")
    if (probability_malignant.dtype.kind not in "iuf"
            or not np.all(np.isfinite(probability_malignant))
            or np.any(probability_malignant < 0)
            or np.any(probability_malignant > 1)):
        raise ValueError("Malignant probabilities must be finite and in [0, 1]")
    matrix = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = (int(value) for value in matrix.ravel())
    confidence = np.maximum(probability_malignant, 1.0 - probability_malignant)
    incorrect = y_pred != y_true
    malignant_count = int(np.sum(y_true == 1))
    result: dict[str, Any] = {
        "n": int(len(y_true)),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "malignant_precision": float(
            precision_score(y_true, y_pred, pos_label=1, zero_division=0)
        ),
        "malignant_sensitivity": float(recall_score(y_true, y_pred, pos_label=1)),
        "specificity": float(tn / (tn + fp)) if tn + fp else None,
        "malignant_f1": float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, probability_malignant)),
        "pr_auc": float(average_precision_score(y_true, probability_malignant)),
        "brier_score": float(brier_score_loss(y_true, probability_malignant)),
        "top_label_ece": top_label_ece(y_true, y_pred, probability_malignant),
        "false_negative_rate": float(fn / malignant_count) if malignant_count else None,
        "confident_errors": {},
    }
    for threshold in CONFIDENCE_THRESHOLDS:
        selected = confidence >= threshold
        selected_count = int(np.sum(selected))
        confident_fn = int(np.sum((y_true == 1) & (y_pred == 0) & selected))
        result["confident_errors"][str(threshold)] = {
            "coverage_count": selected_count,
            "coverage": float(np.mean(selected)),
            "error_count": int(np.sum(incorrect & selected)),
            "selective_risk": (
                float(np.mean(incorrect[selected])) if selected_count else None
            ),
            "malignant_false_negative_count": confident_fn,
            "malignant_false_negative_rate": (
                float(confident_fn / malignant_count) if malignant_count else None
            ),
        }
    result["confident_error_rate_at_0.8"] = result["confident_errors"]["0.8"][
        "selective_risk"
    ]
    result["high_confidence_false_negative_rate_at_0.8"] = result[
        "confident_errors"
    ]["0.8"]["malignant_false_negative_rate"]
    result["confident_error_rate_at_0.9"] = result["confident_errors"]["0.9"][
        "selective_risk"
    ]
    result["high_confidence_false_negative_rate_at_0.9"] = result[
        "confident_errors"
    ]["0.9"]["malignant_false_negative_rate"]
    return result


def _stratified_bootstrap_intervals(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    probability_malignant: np.ndarray,
    iterations: int,
    seed: int,
) -> dict[str, list[float] | None]:
    rng = np.random.default_rng(seed)
    class_indices = [np.flatnonzero(y_true == label) for label in (0, 1)]
    samples: dict[str, list[float]] = {name: [] for name in SUMMARY_METRICS}
    for _ in range(iterations):
        indices = np.concatenate([
            rng.choice(group, size=len(group), replace=True) for group in class_indices
        ])
        metrics = evaluate_predictions(
            y_true[indices], y_pred[indices], probability_malignant[indices]
        )
        for name in SUMMARY_METRICS:
            value = metrics.get(name)
            if value is not None and math.isfinite(float(value)):
                samples[name].append(float(value))
    intervals: dict[str, list[float] | None] = {}
    for name, values in samples.items():
        if values:
            low, high = np.quantile(values, [0.025, 0.975])
            intervals[name] = [float(low), float(high)]
        else:
            intervals[name] = None
    return intervals


def run_experiment(
    x: np.ndarray,
    y: np.ndarray,
    feature_names: list[str],
    dataset_metadata: dict[str, Any],
    n_splits: int = 5,
    n_repeats: int = 10,
    seed: int = 42,
    bootstrap_iterations: int = 1000,
) -> dict[str, Any]:
    x = np.asarray(x)
    y = np.asarray(y)
    if x.ndim != 2 or y.ndim != 1 or len(x) != len(y):
        raise ValueError("Features must be a 2-D matrix aligned with 1-D labels")
    if not x.shape[1]:
        raise ValueError("At least one feature is required")
    if x.dtype.kind not in "iuf" or not np.all(np.isfinite(x)):
        raise ValueError("Features must be real, finite numbers")
    if y.dtype.kind not in "iu" or set(np.unique(y).tolist()) != {0, 1}:
        raise ValueError("Both classes are required and must be integers 0/1")
    if (len(feature_names) != x.shape[1]
            or any(not isinstance(name, str) or not name.strip()
                   for name in feature_names)
            or len(set(feature_names)) != len(feature_names)):
        raise ValueError("Feature names must be unique, nonempty and match columns")
    for name, value, lower, upper in (
        ("n_splits", n_splits, 2, None),
        ("n_repeats", n_repeats, 1, None),
        ("bootstrap_iterations", bootstrap_iterations, 1, None),
        ("seed", seed, 0, 2**32 - 1),
    ):
        if (isinstance(value, (bool, np.bool_))
                or not isinstance(value, (int, np.integer))
                or value < lower or (upper is not None and value > upper)):
            raise ValueError(f"Invalid {name}: {value!r}")
    n_splits, n_repeats, bootstrap_iterations, seed = map(
        int, (n_splits, n_repeats, bootstrap_iterations, seed)
    )
    feature_names = list(feature_names)
    if int(np.min(np.bincount(y.astype(np.int8), minlength=2))) < n_splits:
        raise ValueError("Each class must have at least n_splits rows")
    if len(y) - math.ceil(len(y) / n_splits) < 5:
        raise ValueError("KNN requires at least five training rows in every fold")
    # Metric and split functions receive a stable, explicit representation.
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.int8)
    if not np.all(np.isfinite(x)):
        raise ValueError("Features overflowed the float64 representation")

    # Without a verified patient/group key, identical feature vectors must not
    # be scattered across training and held-out folds (even if labels disagree).
    duplicate_features = len(y) - len(np.unique(x, axis=0))
    if duplicate_features:
        raise ValueError(
            f"Found {duplicate_features} duplicate feature rows; "
            "resolve provenance or use a separately validated grouped protocol"
        )
    canonical = _fingerprint(x, y, feature_names)
    if ("sha256_canonical_data" in dataset_metadata
            and dataset_metadata["sha256_canonical_data"] != canonical):
        raise ValueError("Dataset canonical fingerprint does not match inputs")

    splitter = RepeatedStratifiedKFold(
        n_splits=n_splits, n_repeats=n_repeats, random_state=seed
    )
    models = ("decision_tree", "knn")
    per_repeat: dict[str, list[dict[str, Any]]] = {name: [] for name in models}
    oof_by_repeat: dict[str, list[tuple[np.ndarray, np.ndarray]]] = {
        name: [] for name in models
    }
    current_repeat = -1
    predictions: dict[str, np.ndarray] = {}
    probabilities: dict[str, np.ndarray] = {}
    seen = np.zeros(len(y), dtype=bool)
    split_count = 0

    for split_index, (train_indices, test_indices) in enumerate(splitter.split(x, y)):
        split_count += 1
        repeat_index = split_index // n_splits
        if repeat_index >= n_repeats:
            raise RuntimeError("Splitter returned too many folds")
        if repeat_index != current_repeat:
            current_repeat = repeat_index
            seen.fill(False)
            predictions = {
                name: np.full(len(y), -1, dtype=np.int8) for name in models
            }
            probabilities = {
                name: np.full(len(y), np.nan, dtype=np.float64) for name in models
            }

        train_indices = np.asarray(train_indices)
        test_indices = np.asarray(test_indices)
        for indices in (train_indices, test_indices):
            if (indices.ndim != 1 or indices.dtype.kind not in "iu"
                    or not len(indices) or np.any(indices < 0)
                    or np.any(indices >= len(y))
                    or len(np.unique(indices)) != len(indices)):
                raise RuntimeError("Invalid fold indices")
        if (len(train_indices) + len(test_indices) != len(y)
                or np.intersect1d(train_indices, test_indices).size):
            raise RuntimeError("Train and test parts must partition every row")
        if np.any(seen[test_indices]):
            raise RuntimeError("A row appeared in multiple test folds of one repeat")
        if len(train_indices) < 5 or len(np.unique(y[train_indices])) != 2:
            raise RuntimeError("Training fold cannot fit the specified models")
        seen[test_indices] = True

        estimators = {
            "decision_tree": DecisionTreeClassifier(random_state=seed),
            "knn": make_pipeline(
                StandardScaler(),
                KNeighborsClassifier(n_neighbors=5),
            ),
        }
        for name, estimator in estimators.items():
            estimator.fit(x[train_indices], y[train_indices])
            predictions[name][test_indices] = estimator.predict(x[test_indices])
            class_positions = np.flatnonzero(estimator.classes_ == 1)
            if len(class_positions) != 1:
                raise RuntimeError(f"{name} did not expose malignant class 1")
            probabilities[name][test_indices] = estimator.predict_proba(
                x[test_indices]
            )[:, class_positions[0]]

        fold_index = (split_index % n_splits) + 1
        if fold_index == n_splits:
            if not np.all(seen):
                raise RuntimeError("Test folds did not cover all rows")
            for name in models:
                if np.any(predictions[name] < 0) or np.any(
                    ~np.isfinite(probabilities[name])
                ):
                    raise RuntimeError(f"Incomplete out-of-fold predictions for {name}")
                per_repeat[name].append(
                    evaluate_predictions(y, predictions[name], probabilities[name])
                )
                oof_by_repeat[name].append(
                    (predictions[name].copy(), probabilities[name].copy())
                )

    if split_count != n_splits * n_repeats:
        raise RuntimeError("Splitter returned too few folds")

    summaries: dict[str, Any] = {}
    for name in models:
        repeat_metrics = per_repeat[name]
        summary: dict[str, Any] = {}
        for metric in SUMMARY_METRICS:
            values = np.asarray(
                [item[metric] for item in repeat_metrics if item[metric] is not None],
                dtype=np.float64,
            )
            summary[metric] = ({
                "mean": float(np.mean(values)),
                "sd_across_repeats": float(np.std(values, ddof=1))
                if len(values) > 1 else 0.0,
                "min": float(np.min(values)),
                "max": float(np.max(values)),
            } if len(values) else {
                "mean": None,
                "sd_across_repeats": None,
                "min": None,
                "max": None,
            })
        first_predictions, first_probabilities = oof_by_repeat[name][0]
        summary["repeat_1_oof_stratified_bootstrap_95pct_ci"] = (
            _stratified_bootstrap_intervals(
                y,
                first_predictions,
                first_probabilities,
                iterations=bootstrap_iterations,
                seed=seed,
            )
        )
        summary["per_repeat"] = repeat_metrics
        summaries[name] = summary

    duplicate_rows = len(y) - len(np.unique(np.column_stack((x, y)), axis=0))
    return {
        "dataset": {
            **dataset_metadata,
            "sha256_canonical_data": canonical,
            "exact_duplicate_feature_rows": duplicate_features,
            "n_rows": int(len(y)),
            "n_features": int(x.shape[1]),
            "feature_names": feature_names,
            "benign_count": int(np.sum(y == 0)),
            "malignant_count": int(np.sum(y == 1)),
            "exact_duplicate_feature_label_rows": int(duplicate_rows),
            "patient_level_separation": "not established; no patient key available",
            "duplicate_feature_policy": "reject identical feature rows; not a patient deduplication test",
        },
        "protocol": {
            "splitter": "RepeatedStratifiedKFold",
            "verified_fold_count": split_count,
            "fold_integrity": "disjoint train/test partitions; each row tested exactly once per repeat",
            "n_splits": n_splits,
            "n_repeats": n_repeats,
            "seed": seed,
            "positive_class": "malignant (1)",
            "decision_tree": "DecisionTreeClassifier(random_state=seed)",
            "knn": "StandardScaler + KNeighborsClassifier(n_neighbors=5)",
            "class_weighting_or_resampling": "none; stratification only",
            "hyperparameter_selection": "none",
            "confidence_thresholds": list(CONFIDENCE_THRESHOLDS),
            "top_label_ece_bins": 10,
            "pr_auc_definition": "sklearn.metrics.average_precision_score",
            "calibration": "scores evaluated as emitted; no calibration model fitted",
            "bootstrap": (
                f"{bootstrap_iterations} stratified row bootstrap replicates of "
                "the first repeat's out-of-fold predictions; conditional on its "
                "fitted fold models, not a full training-procedure interval"
            ),
        },
        "software": {
            "python": __import__("platform").python_version(),
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
        },
        "metrics": summaries,
    }


def write_results(path: Path, results: dict[str, Any]) -> None:
    """Replace a results file only after complete strict JSON serialization."""
    payload = json.dumps(results, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--csv",
        type=Path,
        help=(
            "optional original data.csv (diagnosis M/B or 1/0); without it, "
            "use scikit-learn's packaged Wisconsin Diagnostic dataset"
        ),
    )
    parser.add_argument("--splits", type=int, default=5)
    parser.add_argument("--repeats", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--bootstrap", type=int, default=1000)
    parser.add_argument("--output", type=Path, help="optional JSON results path")
    args = parser.parse_args()
    if args.splits < 2 or args.repeats < 1 or args.bootstrap < 1:
        parser.error("--splits must be >=2; --repeats and --bootstrap must be >=1")

    if args.csv and args.output and args.csv.resolve() == args.output.resolve():
        parser.error("--output must not overwrite the input CSV")
    if args.csv:
        x, y, names, metadata = load_wdbc_csv(args.csv)
    else:
        x, y, names, metadata = load_sklearn_wdbc()
    results = run_experiment(
        x, y, names, metadata,
        n_splits=args.splits,
        n_repeats=args.repeats,
        seed=args.seed,
        bootstrap_iterations=args.bootstrap,
    )
    for model_name, model_results in results["metrics"].items():
        print(f"\n{model_name} (mean over {args.repeats} repeated CV runs)")
        for metric in SUMMARY_METRICS:
            summary = model_results[metric]
            if summary["mean"] is None:
                print(f"  {metric}: not estimable")
            else:
                print(
                    f"  {metric}: mean={summary['mean']:.4f}, "
                    f"repeat SD={summary['sd_across_repeats']:.4f}, "
                    f"range=[{summary['min']:.4f}, {summary['max']:.4f}]"
                )
        print("  first-repeat OOF stratified-bootstrap 95% intervals:")
        for metric, interval in model_results[
            "repeat_1_oof_stratified_bootstrap_95pct_ci"
        ].items():
            print(f"    {metric}: {interval}")

    if args.output:
        write_results(args.output, results)
        print(f"\nFull per-repeat results written to {args.output}")


if __name__ == "__main__":
    main()
