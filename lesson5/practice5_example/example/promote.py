#!/usr/bin/env python3
import os
from pathlib import Path

import joblib
import mlflow
from mlflow import MlflowClient

from src.bundle import make_bundle
from src.const import EXPERIMENT, METRIC_COST, METRIC_FIX, MODEL_NAME
from src.data import fixture_frame
from src.models import predict_proba_pos
from src.tracking import confirm_fixture, select_champion


def run_to_row(run):
    return {
        "name": run.info.run_name,
        "run_id": run.info.run_id,
        "status": run.info.status,
        "valid_cost": run.data.metrics.get(METRIC_COST),
        "valid_auc": run.data.metrics.get("valid_auc"),
        "fixture_score": run.data.metrics.get(METRIC_FIX),
        "git_dirty": run.data.tags.get("git_dirty", "true"),
        "data_sha": run.data.tags.get("data_sha"),
        "max_depth": run.data.params.get("max_depth", "none"),
    }


def main():
    uri = os.environ.get("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    mlflow.set_tracking_uri(uri)
    client = MlflowClient()
    exp = client.get_experiment_by_name(EXPERIMENT)
    if exp is None:
        raise SystemExit("no experiment")
    runs = client.search_runs([exp.experiment_id], max_results=50)
    rows = [run_to_row(run) for run in runs]
    if os.environ.get("ALLOW_DIRTY") == "1":
        print("WARNING ALLOW_DIRTY=1: тестовый обход git_dirty")
        for row in rows:
            row["git_dirty"] = "false"
    best = select_champion(rows)
    if best is None:
        raise SystemExit("no candidate")
    loaded = mlflow.sklearn.load_model("runs:/{0}/model".format(best["run_id"]))
    got = float(predict_proba_pos(loaded, fixture_frame())[0])
    if not confirm_fixture(got, best["fixture_score"]):
        raise SystemExit("gate fail: load {0} != logged {1}".format(got, best["fixture_score"]))
    try:
        client.create_registered_model(MODEL_NAME)
    except Exception:
        pass
    version = client.create_model_version(
        MODEL_NAME,
        "runs:/{0}/model".format(best["run_id"]),
        run_id=best["run_id"],
    )
    client.set_registered_model_alias(MODEL_NAME, "champion", version.version)
    bundle = make_bundle(loaded, got, best["run_id"], best["data_sha"])
    path = Path("artifacts/champion.joblib")
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path)
    print(
        "champion {name}@champion -> v{version} run={run} {run_id} cost={cost} digest={digest}".format(
            name=MODEL_NAME,
            version=version.version,
            run=best["name"],
            run_id=best["run_id"],
            cost=best["valid_cost"],
            digest=bundle["digest"],
        )
    )


if __name__ == "__main__":
    main()
