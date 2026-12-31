"""Verify the packaged WDBC experiment and its held-out errors, without patient data files."""
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from .repeated_cv import load_sklearn_wdbc, run_experiment

ROOT = Path(__file__).resolve().parents[1] / 'evidence' / 'v1.0.0'
DATA = 'b944e601f2291e48e880d1a25534eb22fabe5d13c359d2c2729e846398e567e4'


def match(actual, expected, path='report'):
    """Exact structure, counts and labels. Allow only small absolute float drift."""
    if type(actual) is not type(expected):
        raise ValueError(f'{path}: type changed')
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError(f'{path}: fields changed')
        for k, v in expected.items():
            match(actual[k], v, f'{path}.{k}')
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(f'{path}: length changed')
        for i, value in enumerate(expected):
            match(actual[i], value, f'{path}[{i}]')
    elif isinstance(expected, float):
        if not math.isfinite(actual) or not math.isclose(actual, expected, rel_tol=0, abs_tol=1e-12):
            raise ValueError(f'{path}: {actual} differs from {expected}')
    elif actual != expected:
        raise ValueError(f'{path}: {actual} differs from {expected}')


def direct_check(report):
    """Reconstruct splits by advancing one random state, then fit each model by hand."""
    data = load_breast_cancer()
    x = data.data
    y = (data.target_names[data.target] == 'malignant').astype('u1')
    labels = json.dumps(list(data.feature_names), separators=(',', ':')).encode()
    digest = sha256(labels + x.astype('<f8').tobytes() + y.tobytes()).hexdigest()
    match(digest, DATA)
    match(report['dataset']['sha256_canonical_data'], DATA)
    match((len(y), int(y.sum()), x.shape[1]), (569, 212, 30))
    for key, value in dict(seed=42, n_splits=5, n_repeats=10, verified_fold_count=50,
                           positive_class='malignant (1)').items():
        match(report['protocol'][key], value, key)
    rng = np.random.RandomState(42)
    comparisons = []
    for repeat in range(10):
        visits = np.zeros(len(y), dtype=int)
        scores = {model: np.full(len(y), np.nan) for model in ('knn', 'decision_tree')}
        splitter = StratifiedKFold(5, shuffle=True, random_state=rng)
        for train, test in splitter.split(x, y):
            if np.intersect1d(train, test).size or np.union1d(train, test).size != len(y):
                raise ValueError('Invalid partition')
            np.add.at(visits, test, 1)
            scale = StandardScaler().fit(x[train])
            knn = KNeighborsClassifier(n_neighbors=5).fit(scale.transform(x[train]), y[train])
            tree = DecisionTreeClassifier(random_state=42).fit(x[train], y[train])
            scores['knn'][test] = knn.predict_proba(scale.transform(x[test]))[:, 1]
            scores['decision_tree'][test] = tree.predict_proba(x[test])[:, 1]
        if not np.all(visits == 1):
            raise ValueError('Missing or repeated held-out row')
        correct = {}
        for model, score in scores.items():
            if not np.isfinite(score).all():
                raise ValueError('Missing probability')
            prediction = score > 0.5
            correct[model] = prediction == y
            tn, fp, fn, tp = np.bincount(2*y + prediction, minlength=4).tolist()
            # Pairwise probability ranking, including half credit for tied scores.
            pairs = score[y == 1, None] - score[y == 0]
            checks = dict(tn=tn, fp=fp, fn=fn, tp=tp, accuracy=(tn+tp)/len(y),
                          malignant_sensitivity=tp/(tp+fn), specificity=tn/(tn+fp),
                          roc_auc=float((pairs > 0).mean() + .5*(pairs == 0).mean()),
                          brier_score=float(np.mean((score - y)**2)))
            rows = report['metrics'][model]['per_repeat']
            match(len(rows), 10)
            for k, value in checks.items():
                match(rows[repeat][k], value, f'{model}.{repeat+1}.{k}')
        a, b = correct['knn'], correct['decision_tree']
        comparisons.append(dict(repeat=repeat+1, knn_only=int((a & ~b).sum()),
                                tree_only=int((b & ~a).sum()), both_correct=int((a & b).sum()),
                                both_wrong=int((~a & ~b).sum())))
    return comparisons


def main():
    archive = json.loads((ROOT / 'repeated_cv.json').read_text())
    match(archive['software'], dict(python='3.12.16', numpy='2.3.5', scikit_learn='1.8.0'))
    match(archive['dataset']['sklearn_version'], '1.8.0')
    pairs = direct_check(archive)
    match(pairs, json.loads((ROOT / 'paired.json').read_text()))
    # Versions describe each execution environment, not the statistical outputs.
    replay = json.loads(json.dumps(run_experiment(*load_sklearn_wdbc()), allow_nan=False))
    print('Replaying with', replay.pop('software'))
    archive.pop('software')
    for report in (replay, archive):
        report['dataset'].pop('sklearn_version')
    match(replay, archive)
    print('Verified 50 splits, both models, all report fields and paired counts.')


if __name__ == '__main__':
    main()
