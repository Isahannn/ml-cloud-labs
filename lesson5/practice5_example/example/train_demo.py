#!/usr/bin/env python3
"""Показательный прогон на паре: бумага → один run → бандл → HTTP → карточка."""
import os

import mlflow
from fastapi.testclient import TestClient

from src.const import FIXTURE, FIXTURE_ID
from src.data import data_sha, make_frames
from src.tracking import log_run, select_champion


PAPER = [
    {
        "name": "R-A",
        "run_id": "a",
        "status": "FINISHED",
        "valid_auc": 0.91,
        "valid_cost": 540,
        "fixture_score": 0.42,
        "git_dirty": "false",
        "data_sha": "de4d01aa22bb",
        "max_depth": 6,
    },
    {
        "name": "R-B",
        "run_id": "b",
        "status": "FINISHED",
        "valid_auc": 0.84,
        "valid_cost": 410,
        "fixture_score": 0.42,
        "git_dirty": "false",
        "data_sha": "de4d01aa22bb",
        "max_depth": 3,
    },
    {
        "name": "R-C",
        "run_id": "c",
        "status": "FINISHED",
        "valid_auc": 0.80,
        "valid_cost": 390,
        "fixture_score": 0.42,
        "git_dirty": "true",
        "data_sha": "de4d01aa22bb",
        "max_depth": 3,
    },
    {
        "name": "R-D",
        "run_id": "d",
        "status": "FINISHED",
        "valid_auc": 0.88,
        "valid_cost": 300,
        "fixture_score": 0.42,
        "git_dirty": "false",
        "data_sha": "",
        "max_depth": 4,
    },
]


def main():
    winner = select_champion(PAPER)
    print("paper champion:", winner["name"], "cost", winner["valid_cost"], "auc", winner["valid_auc"])
    print("not R-A (auc), not R-C (dirty), not R-D (no data_sha)")

    os.environ.setdefault("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    train_df, valid_df, _test = make_frames()
    sha = data_sha(train_df, valid_df)
    print("data_sha", sha, "fixture", FIXTURE_ID, FIXTURE)
    run_id = log_run(
        {"name": "R-2207", "family": "tree", "max_depth": 3},
        train_df,
        valid_df,
        sha,
    )
    print("logged", run_id)

    os.environ["ALLOW_DIRTY"] = "1"
    import promote

    promote.main()

    os.environ["MODEL_PATH"] = "artifacts/champion.joblib"
    from app import build_app
    from src.audit import build_audit

    payload = {"request_id": "req-19f2"}
    payload.update(FIXTURE)
    with TestClient(build_app()) as client:
        health = client.get("/healthz")
        scored = client.post("/v1/score", json=payload)
        bad = client.post("/v1/score", json=dict(payload, hour=25))
    print("health", health.status_code, health.json())
    print("score", scored.status_code, scored.json())
    bundle = __import__("joblib").load("artifacts/champion.joblib")
    print("audit", build_audit(scored.json(), bundle))
    print("hour25", bad.status_code)
    os.environ["MODEL_PATH"] = "artifacts/missing.joblib"
    with TestClient(build_app()) as client:
        down = client.get("/healthz")
        short = client.post("/v1/score", json=payload)
        far = client.post("/v1/score", json=dict(payload, distance_km=25))
    print("no-model health", down.status_code)
    print("fallback near", short.json())
    print("fallback far", far.json())


if __name__ == "__main__":
    main()
