"""Generic fixed ridge-score and rank metrics for an offline research audit."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.local_runtime/annotation_replay_deps'))
import numpy as np

def rank_metrics(y, score):
    y = np.asarray(y, dtype=np.int8); score = np.asarray(score, dtype=np.float64)
    assert y.ndim == score.ndim == 1 and len(y) == len(score) and len(y)
    assert np.isin(y, [0, 1]).all() and np.isfinite(score).all()
    positives = int(y.sum()); negatives = len(y)-positives
    order = np.argsort(-score, kind='stable'); sorted_y = y[order]; sorted_scores = score[order]
    ends = np.r_[np.flatnonzero(sorted_scores[:-1] != sorted_scores[1:]), len(y)-1]
    tp = np.cumsum(sorted_y, dtype=np.int64)[ends]; precision = tp / (ends+1)
    ap = float(np.sum(np.diff(np.r_[0, tp]) * precision) / positives) if positives else None
    auc = None
    if positives and negatives:
        ascending = np.argsort(score, kind='stable'); s = score[ascending]; yy = y[ascending]
        boundaries = np.r_[0, np.flatnonzero(s[:-1] != s[1:])+1, len(y)]
        positive_rank_sum = 0.0
        for start, end in zip(boundaries[:-1], boundaries[1:]):
            positive_rank_sum += float(yy[start:end].sum()) * (start+1+end)/2
        auc = float((positive_rank_sum-positives*(positives+1)/2)/(positives*negatives))
    return {'n': len(y), 'positives': positives, 'negatives': negatives, 'ap': ap, 'auc': auc,
            'constant_score_ap': positives/len(y) if positives else None}

def fit_ridge(x, y):
    x = np.asarray(x, dtype=np.float64); y = np.asarray(y, dtype=np.float64)
    assert len(x) == len(y) and x.ndim == 2 and np.isfinite(y).all()
    medians = np.array([np.median(column[np.isfinite(column)]) if np.isfinite(column).any() else 0.0 for column in x.T])
    filled = np.where(np.isfinite(x), x, medians)
    means = filled.mean(axis=0); scale = filled.std(axis=0)
    scale = np.where(scale > 1e-12, scale, 1.0)
    z = (filled-means)/scale; intercept = float(y.mean())
    matrix = z.T@z/len(z)+np.eye(z.shape[1])
    rhs = z.T@(y-intercept)/len(z)
    beta = np.linalg.solve(matrix, rhs)
    return {'medians': medians, 'means': means, 'scales': scale, 'beta': beta, 'intercept': np.array(intercept),
            'training_rows': np.array(len(y)), 'lambda': np.array(1.0),
            'normal_equation_residual_max': np.array(np.max(np.abs(matrix@beta-rhs)))}

def predict(x, model):
    filled = np.where(np.isfinite(x), x, model['medians'])
    return ((filled-model['means'])/model['scales'])@model['beta']+float(model['intercept'])
