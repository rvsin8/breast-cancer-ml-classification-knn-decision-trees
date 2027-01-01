"""Research-only nested evaluation on the packaged WDBC development cohort."""
from __future__ import annotations

import argparse
import platform
from pathlib import Path

import numpy as np
import scipy
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from experiments.repeated_cv import evaluate_predictions, load_sklearn_wdbc, write_results

MODELS = ("prevalence", "tree", "knn", "logistic", "nested_calibrated")
NOISE_LEVELS = (0.1, 0.25, 0.5)
CONFIDENCE = (0.8, 0.9, 0.95)
SENSITIVITY_TARGET = 0.95


def probability(model, x):
    result = model.predict_proba(x)[:, list(model.classes_).index(1)]
    if not np.all(np.isfinite(result)) or np.any((result < 0) | (result > 1)):
        raise ValueError("invalid malignant probabilities")
    return result


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p)).reshape(-1, 1)


def sensitivity_threshold(y, p, target=SENSITIVITY_TARGET):
    """Largest observed malignant score retaining at least target recall."""
    if not 0 < target <= 1 or y.shape != p.shape or not np.all(np.isfinite(p)):
        raise ValueError("invalid threshold inputs")
    positive = np.sort(p[y == 1])[::-1]
    if not len(positive):
        raise ValueError("no malignant observations")
    return float(positive[int(np.ceil(target * len(positive))) - 1])


def decision_metrics(y, pred):
    malignant = y == 1
    benign = y == 0
    return {
        "sensitivity": float(np.mean(pred[malignant] == 1)),
        "specificity": float(np.mean(pred[benign] == 0)),
        "false_negatives": int(np.sum(malignant & (pred == 0))),
        "false_positives": int(np.sum(benign & (pred == 1))),
        "malignant_count": int(np.sum(malignant)),
        "benign_count": int(np.sum(benign)),
    }


def selective_metrics(y, p, tau):
    pred = (p >= 0.5).astype(int)
    accepted = np.maximum(p, 1 - p) >= tau
    malignant = y == 1
    errors = pred != y
    nm = int(np.sum(accepted & malignant))
    n = int(accepted.sum())
    return {
        "accepted": n, "coverage": n / len(y),
        "accepted_malignant": nm,
        "malignant_coverage": nm / int(malignant.sum()),
        "errors": int(np.sum(errors & accepted)),
        "selective_risk": float(np.mean(errors[accepted])) if n else None,
        "malignant_selective_risk": float(np.mean(errors[accepted & malignant])) if nm else None,
    }


def split_roles(y, outer_train, seed):
    dev, tune = train_test_split(outer_train, test_size=0.2, stratify=y[outer_train], random_state=seed)
    fit, cal = train_test_split(dev, test_size=0.25, stratify=y[dev], random_state=seed + 1)
    roles = (fit, cal, tune)
    if len(np.unique(np.concatenate(roles))) != len(outer_train) or not np.array_equal(
        np.sort(np.concatenate(roles)), np.sort(outer_train)
    ):
        raise RuntimeError("development/calibration/threshold roles overlap or omit rows")
    if any(len(np.unique(y[r])) != 2 for r in roles):
        raise ValueError("each role requires both classes")
    return roles


def search(seed):
    # CV selection occurs only on the fit partition; the selector itself is
    # evaluated as a procedure, not a claim that the most frequent model wins.
    pipeline = Pipeline([("scale", StandardScaler()), ("model", LogisticRegression())])
    grid = [
        {"model": [LogisticRegression(max_iter=3000, random_state=seed)], "model__C": [0.1, 1, 10]},
        {"model": [KNeighborsClassifier()], "model__n_neighbors": [3, 5, 11, 21], "model__weights": ["uniform", "distance"]},
        {"model": [DecisionTreeClassifier(random_state=seed)], "model__max_depth": [2, 4, 6], "model__min_samples_leaf": [5, 10]},
        {"model": [SVC(probability=True, random_state=seed)], "model__C": [0.1, 1, 10], "model__gamma": ["scale", "auto"]},
    ]
    return GridSearchCV(pipeline, grid, scoring="roc_auc", cv=StratifiedKFold(4, shuffle=True, random_state=seed),
                        n_jobs=1, error_score="raise")


def score(y, p):
    result = evaluate_predictions(y, (p >= .5).astype(int), p)
    result["log_loss"] = float(log_loss(y, p, labels=[0, 1]))
    result["selective"] = {str(t): selective_metrics(y, p, t) for t in CONFIDENCE}
    return result


def paired_interval(y, p_new, p_old, seed, iterations=1000):
    """Conditional paired row bootstrap on one OOF repeat, not training uncertainty."""
    rng = np.random.default_rng(seed)
    ix = [np.flatnonzero(y == label) for label in (0, 1)]
    differences = []
    for _ in range(iterations):
        rows = np.concatenate([rng.choice(i, len(i), replace=True) for i in ix])
        # Brier improvement >0 is better; sensitivity difference >0 is better.
        a, b, truth = p_new[rows], p_old[rows], y[rows]
        differences.append([np.mean((b-truth)**2 - (a-truth)**2),
                            np.mean((a[truth==1]>=.5).astype(int)-(b[truth==1]>=.5).astype(int))])
    q = np.quantile(differences, [.025, .975], axis=0)
    return {"brier_improvement": q[:, 0].tolist(), "sensitivity_difference": q[:, 1].tolist(),
            "iterations": iterations, "scope": "first-repeat paired OOF row bootstrap; conditional on fitted folds"}


def run(repeats=5, folds=5, seed=42):
    if type(repeats) is not int or not 1 <= repeats <= 30 or type(folds) is not int or not 3 <= folds <= 10:
        raise ValueError("repeats must be 1–30 and folds 3–10")
    x, y, names, metadata = load_sklearn_wdbc()
    if len(np.unique(x, axis=0)) != len(y):
        raise ValueError("duplicate features")
    rows = []
    first = None
    with threadpool_limits(limits=1):
        for repeat in range(repeats):
            rs = seed + repeat * 101
            oof = {name: np.full(len(y), np.nan) for name in MODELS}
            raw = np.full(len(y), np.nan)
            threshold_pred = np.full(len(y), -1)
            stress = {str(n): np.full(len(y), np.nan) for n in NOISE_LEVELS}
            thresholds, selected = [], []
            count = np.zeros(len(y), dtype=int)
            for fold, (tr, te) in enumerate(StratifiedKFold(folds, shuffle=True, random_state=rs).split(x, y)):
                fs = rs + fold * 3
                count[te] += 1
                fit, cal, tune = split_roles(y, tr, fs)
                if np.intersect1d(np.concatenate([fit, cal, tune]), te).size:
                    raise RuntimeError("outer test overlap")
                baselines = {
                    "prevalence": DummyClassifier(strategy="prior"),
                    "tree": DecisionTreeClassifier(random_state=seed),
                    "knn": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
                    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, random_state=seed)),
                }
                for name, model in baselines.items():
                    model.fit(x[tr], y[tr])
                    oof[name][te] = probability(model, x[te])
                model = search(fs).fit(x[fit], y[fit])
                selected.append({k: str(v) if k == "model" else v for k, v in model.best_params_.items()})
                calibrator = LogisticRegression(C=1, max_iter=2000).fit(logit(probability(model, x[cal])), y[cal])
                def calibrated(z):
                    return probability(calibrator, logit(probability(model, z)))
                threshold = sensitivity_threshold(y[tune], calibrated(x[tune]))
                thresholds.append(threshold)
                raw[te] = probability(model, x[te])
                oof["nested_calibrated"][te] = calibrated(x[te])
                threshold_pred[te] = (oof["nested_calibrated"][te] >= threshold).astype(int)
                # Artificial feature perturbations, same held-out cases and labels.
                # Scale is estimated without outside-fold data. Not clinical shift.
                noise = np.random.default_rng(fs).normal(size=x[te].shape) * x[tr].std(axis=0)
                for level in NOISE_LEVELS:
                    stress[str(level)][te] = calibrated(x[te] + level * noise)
            if not np.all(count == 1) or not all(np.isfinite(p).all() for p in [*oof.values(), raw, *stress.values()]) or np.any(threshold_pred < 0):
                raise RuntimeError("OOF coverage failure")
            if first is None:
                first = {name: p.copy() for name, p in oof.items()}
            rows.append({"models": {name: score(y, p) for name, p in oof.items()},
                         "uncalibrated_selected": score(y, raw),
                         "threshold_decisions": decision_metrics(y, threshold_pred),
                         "thresholds": thresholds, "selected_models": selected,
                         "stress": {k: score(y, p) for k, p in stress.items()}})
    keys = ("accuracy", "malignant_sensitivity", "specificity", "roc_auc", "pr_auc", "brier_score", "top_label_ece", "log_loss")
    summary = {name: {k: {"mean": float(np.mean([r["models"][name][k] for r in rows])),
                           "min": float(np.min([r["models"][name][k] for r in rows])),
                           "max": float(np.max([r["models"][name][k] for r in rows]))} for k in keys} for name in MODELS}
    return {"dataset": {**metadata, "rows": len(y), "features": names, "malignant": int(y.sum())},
            "protocol": {"seed": seed, "repeats": repeats, "folds": folds, "inner_folds": 4,
                         "outer_training_roles": "60% model fit/search, 20% calibration, 20% threshold selection",
                         "threshold_target": SENSITIVITY_TARGET, "scope": "internal row-wise validation only; no patient key or independent cohort",
                         "stress": "Gaussian additive noise in units of outer-training feature SD; synthetic, not a clinical shift"},
            "software": {"python": platform.python_version(), "sklearn": sklearn.__version__, "numpy": np.__version__, "scipy": scipy.__version__},
            "summary": summary, "paired_vs_knn": paired_interval(y, first["nested_calibrated"], first["knn"], seed),
            "repeats": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("results/nested_validation.json"))
    args = parser.parse_args()
    write_results(args.output, run(args.repeats, args.folds, args.seed))


if __name__ == "__main__":
    main()
