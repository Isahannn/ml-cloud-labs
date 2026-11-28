import numpy as np
from sklearn.metrics import roc_auc_score

from .const import FN_COST, FP_COST, THRESHOLD


def valid_cost(y_true, proba, threshold=THRESHOLD):
    y_hat = (np.asarray(proba) >= threshold).astype(int)
    y = np.asarray(y_true)
    fp = int(((y_hat == 1) & (y == 0)).sum())
    fn = int(((y_hat == 0) & (y == 1)).sum())
    return fp * FP_COST + fn * FN_COST, fp, fn


def valid_auc(y_true, proba):
    y = np.asarray(y_true)
    if y.min() == y.max():
        return 0.5
    return float(roc_auc_score(y, proba))
