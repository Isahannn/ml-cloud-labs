import os
import subprocess

import mlflow
from mlflow.models import infer_signature

from .const import (
    EXPERIMENT,
    FIXTURE_ID,
    METRIC_AUC,
    METRIC_COST,
    METRIC_FIX,
    THRESHOLD,
)
from .data import fixture_frame, split_xy
from .metrics import valid_auc, valid_cost
from .models import build_model, predict_proba_pos


def git_info():
    try:
        sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
        dirty = (
            subprocess.check_output(
                ["git", "status", "--porcelain"],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            != ""
        )
        return sha[:12], dirty
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return "unknown", True


def log_run(cfg, train_df, valid_df, sha_data):
    Xtr, ytr = split_xy(train_df)
    Xva, yva = split_xy(valid_df)
    model = build_model(cfg["family"], cfg["max_depth"])
    model.fit(Xtr, ytr)
    proba = predict_proba_pos(model, Xva)
    auc = valid_auc(yva, proba)
    cost, _, _ = valid_cost(yva, proba)
    fx = fixture_frame()
    fixture_score = float(predict_proba_pos(model, fx)[0])
    sha, dirty = git_info()

    uri = os.environ.get("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(EXPERIMENT)
    with mlflow.start_run(run_name=cfg["name"]) as run:
        depth = cfg["max_depth"]
        mlflow.log_params(
            {
                "family": cfg["family"],
                "max_depth": "none" if depth is None else int(depth),
                "split": "time_q1",
                "threshold": THRESHOLD,
            }
        )
        mlflow.set_tags(
            {
                "git_sha": sha,
                "git_dirty": str(dirty).lower(),
                "data_sha": sha_data,
                "runtime": "local-cpu",
                "fixture": FIXTURE_ID,
                "owner_metric": METRIC_COST,
            }
        )
        mlflow.log_metrics(
            {
                METRIC_AUC: float(auc),
                METRIC_COST: float(cost),
                METRIC_FIX: fixture_score,
            }
        )
        signature = infer_signature(fx, [fixture_score])
        mlflow.sklearn.log_model(
            model, "model", signature=signature, input_example=fx
        )
        print(
            "{name} {run_id} cost={cost} auc={auc:.3f} fixture={fx:.4f} dirty={dirty}".format(
                name=cfg["name"],
                run_id=run.info.run_id[:8],
                cost=cost,
                auc=auc,
                fx=fixture_score,
                dirty=str(dirty).lower(),
            ),
            flush=True,
        )
        return run.info.run_id


def _depth_key(row):
    raw = row.get("max_depth", "none")
    if raw in (None, "none", "None", ""):
        return 99
    return int(float(raw))


def select_champion(rows):
    eligible = []
    for row in rows:
        status = row.get("status", "FINISHED")
        if status != "FINISHED":
            continue
        if str(row.get("git_dirty", "")).lower() == "true":
            continue
        if not row.get("data_sha"):
            continue
        if row.get("fixture_score") is None or row.get("valid_cost") is None:
            continue
        eligible.append(row)
    if not eligible:
        return None
    return min(eligible, key=lambda row: (float(row["valid_cost"]), _depth_key(row)))


def confirm_fixture(load_score, logged_score, tol=1e-4):
    return abs(float(load_score) - float(logged_score)) <= tol
