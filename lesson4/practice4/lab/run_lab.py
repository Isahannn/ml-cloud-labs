from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import FEATURES, dataframe_sha, generate_snapshots, temporal_split
from variants import get_variant

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"


def main(variant_number: int = 1) -> dict:
    from lab import student as implementation

    variant = get_variant(variant_number)
    implementation.COST_FN = variant["fn"]
    implementation.COST_FP = variant["fp"]

    df = generate_snapshots(
        n_per_month=variant["sample"],
        seed=variant["seed"],
    )
    split = temporal_split(df)
    X_train, y_train = implementation.prepare_xy(split["train"])
    X_valid, y_valid = implementation.prepare_xy(split["valid"])

    models = {
        "logreg": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=500, random_state=84),
        ),
        "hist_gradient_boosting": HistGradientBoostingClassifier(
            max_iter=140,
            learning_rate=0.07,
            max_leaf_nodes=15,
            l2_regularization=2.0,
            random_state=84,
        ),
    }

    validation = {}
    fitted = {}
    for name, model in models.items():
        fitted[name] = model.fit(X_train, y_train)
        probabilities = model.predict_proba(X_valid)[:, 1]
        threshold, _ = implementation.choose_threshold(y_valid, probabilities)
        validation[name] = {
            "auc": round(float(roc_auc_score(y_valid, probabilities)), 4),
            "cost_at_050": implementation.campaign_cost(y_valid, probabilities, 0.50),
            "threshold": threshold,
            "cost_at_chosen": implementation.campaign_cost(
                y_valid, probabilities, threshold
            ),
        }

    selected_name = min(
        validation,
        key=lambda name: validation[name]["cost_at_chosen"],
    )
    threshold = float(validation[selected_name]["threshold"])
    model = fitted[selected_name]

    # Единственное использование Test: после выбора модели и порога.
    X_test, y_test = implementation.prepare_xy(split["test"])
    test_probabilities = model.predict_proba(X_test)[:, 1]
    metrics = {
        "validation": validation,
        "test_once": {
            "auc": round(float(roc_auc_score(y_test, test_probabilities)), 4),
            "cost": implementation.campaign_cost(
                y_test, test_probabilities, threshold
            ),
        },
    }

    memory_gb = implementation.estimate_table_memory_gb(
        rows=variant["rows"],
        columns=variant["columns"],
        bytes_per_value=4,
        overhead=5.0,
    )
    if memory_gb < 8:
        runtime = "single CPU node"
    elif memory_gb < 32:
        runtime = "high-memory CPU node"
    else:
        runtime = "optimize columns/types, then consider Dask/Spark"
    resource_plan = {
        "projected_rows": variant["rows"],
        "projected_columns": variant["columns"],
        "estimated_table_gb_float32": round(memory_gb, 3),
        "estimated_table_gb_float64": round(memory_gb * 2, 3),
        "runtime": runtime,
        "gpu": False,
        "distributed": memory_gb >= 32,
    }
    passport = implementation.build_passport(
        run_id=f"lecture4-student-lab-v{variant_number:02d}",
        data_sha=dataframe_sha(df),
        model_name=selected_name,
        threshold=threshold,
        metrics=metrics,
        resource_plan=resource_plan,
    )

    ARTIFACTS.mkdir(exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "features": list(FEATURES),
            "threshold": threshold,
        },
        ARTIFACTS / "lab_model.joblib",
    )
    (ARTIFACTS / "lab_passport.json").write_text(
        json.dumps(passport, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(
        "LAB_OK",
        json.dumps(
            {
                "variant": variant_number,
                "case": variant["case"],
                "model": selected_name,
                "threshold": threshold,
                "test_once": metrics["test_once"],
                "artifacts": str(ARTIFACTS),
            },
            ensure_ascii=False,
        ),
    )
    return passport


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--variant",
        type=int,
        default=1,
        choices=range(1, 16),
        help="Номер индивидуального варианта: 1–15",
    )
    main(variant_number=parser.parse_args().variant)
