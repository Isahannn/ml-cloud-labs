from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

from .const import SEED


def build_model(family, max_depth):
    if family == "const":
        return DummyClassifier(strategy="prior")
    if family == "logreg":
        return LogisticRegression(max_iter=200, random_state=SEED)
    if max_depth is None:
        raise ValueError("tree requires max_depth")
    return DecisionTreeClassifier(max_depth=int(max_depth), random_state=SEED)


def predict_proba_pos(model, X):
    proba = model.predict_proba(X)
    if proba.shape[1] == 1:
        return proba[:, 0]
    return proba[:, 1]
