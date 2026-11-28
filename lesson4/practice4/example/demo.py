from __future__ import annotations

import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import joblib
import numpy as np
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import FEATURES, dataframe_sha, generate_snapshots, temporal_split

COST_FN = 80
COST_FP = 12
ARTIFACTS = Path(__file__).resolve().parent / "artifacts"


def prepare_xy(frame):
    return frame.loc[:, FEATURES].copy(), frame["y"].astype(int).copy()


def campaign_cost(y_true, probabilities, threshold: float) -> int:
    y = np.asarray(y_true, dtype=int)
    pred = np.asarray(probabilities) >= threshold
    fn = int(((y == 1) & ~pred).sum())
    fp = int(((y == 0) & pred).sum())
    return fn * COST_FN + fp * COST_FP


def choose_threshold(y_valid, p_valid):
    grid = np.round(np.arange(0.20, 0.701, 0.02), 2)
    costs = {float(t): campaign_cost(y_valid, p_valid, float(t)) for t in grid}
    best = min(costs, key=lambda threshold: (costs[threshold], threshold))
    return best, costs


def validation_row(name, y_valid, probabilities) -> dict:
    threshold, _ = choose_threshold(y_valid, probabilities)
    return {
        "model": name,
        "auc": round(float(roc_auc_score(y_valid, probabilities)), 4),
        "cost_at_050": campaign_cost(y_valid, probabilities, 0.50),
        "threshold": threshold,
        "cost_at_chosen": campaign_cost(y_valid, probabilities, threshold),
    }


def main() -> None:
    df = generate_snapshots()
    parts = temporal_split(df)
    X_train, y_train = prepare_xy(parts["train"])
    X_valid, y_valid = prepare_xy(parts["valid"])

    models = {
        "logreg": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=500, random_state=42),
        ),
        "hist_gradient_boosting": HistGradientBoostingClassifier(
            max_iter=160,
            learning_rate=0.06,
            max_leaf_nodes=15,
            l2_regularization=2.0,
            random_state=42,
        ),
    }

    rows = [
        validation_row("constant", y_valid, np.zeros(len(y_valid), dtype=float))
    ]
    fitted = {}
    valid_probabilities = {}
    for name, model in models.items():
        fitted[name] = model.fit(X_train, y_train)
        valid_probabilities[name] = model.predict_proba(X_valid)[:, 1]
        rows.append(validation_row(name, y_valid, valid_probabilities[name]))

    candidates = [row for row in rows if row["model"] != "constant"]
    selected = min(candidates, key=lambda row: row["cost_at_chosen"])
    selected_model = fitted[selected["model"]]
    selected_threshold = float(selected["threshold"])

    X_test, y_test = prepare_xy(parts["test"])
    p_test = selected_model.predict_proba(X_test)[:, 1]
    test_metrics = {
        "auc": round(float(roc_auc_score(y_test, p_test)), 4),
        "cost": campaign_cost(y_test, p_test, selected_threshold),
    }

    estimated_gb = len(df) * len(FEATURES) * 4 * 5 / 1024**3
    resource_plan = {
        "estimated_table_gb": round(estimated_gb, 6),
        "runtime": "single CPU node",
        "reason": "Данные малы; GPU и распределённый фреймворк добавят накладные расходы.",
    }

    ARTIFACTS.mkdir(exist_ok=True)
    joblib.dump(
        {
            "model": selected_model,
            "features": list(FEATURES),
            "threshold": selected_threshold,
        },
        ARTIFACTS / "model.joblib",
    )
    passport = {
        "run_id": "lecture4-classroom-demo",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "sklearn": sklearn.__version__,
        "data_sha": dataframe_sha(df),
        "features": list(FEATURES),
        "model": selected["model"],
        "threshold": selected_threshold,
        "cost_matrix": {"fn": COST_FN, "fp": COST_FP},
        "split": {"train": "2026-01", "valid": "2026-02", "test": "2026-03"},
        "validation": rows,
        "test_once": test_metrics,
        "resource_plan": resource_plan,
    }
    (ARTIFACTS / "passport.json").write_text(
        json.dumps(passport, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("VALIDATION", json.dumps(rows, ensure_ascii=False))
    print("SELECTED", selected["model"], "threshold", selected_threshold)
    print("TEST_ONCE", json.dumps(test_metrics, ensure_ascii=False))
    print("MEMORY_GB", resource_plan["estimated_table_gb"])
    print("SAVED", ARTIFACTS)


if __name__ == "__main__":
    main()
