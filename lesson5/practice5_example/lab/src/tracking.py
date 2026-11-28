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
    """Логирует один прогон cfg (fit на январе, метрики на феврале) и возвращает run_id.

    Март (test) сюда не передаётся и не логируется.
    """
    X_train, y_train = split_xy(train_df)
    X_valid, y_valid = split_xy(valid_df)
    model = build_model(cfg["family"], cfg["max_depth"])
    model.fit(X_train, y_train)
    proba = predict_proba_pos(model, X_valid)
    auc = valid_auc(y_valid, proba)
    cost, fp, fn = valid_cost(y_valid, proba)
    fx = fixture_frame()
    fixture_score = float(predict_proba_pos(model, fx)[0])
    git_sha, dirty = git_info()

    uri = os.environ.get("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(EXPERIMENT)
    depth = cfg["max_depth"]
    with mlflow.start_run(run_name=cfg["name"]) as run:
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
                "git_sha": git_sha,
                "git_dirty": str(bool(dirty)).lower(),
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
        mlflow.sklearn.log_model(model, "model", signature=signature, input_example=fx)
        print(
            "{name} {rid} cost={cost} fp={fp} fn={fn} auc={auc:.4f} fixture={fs:.6f} dirty={dirty}".format(
                name=cfg["name"],
                rid=run.info.run_id[:8],
                cost=cost,
                fp=fp,
                fn=fn,
                auc=auc,
                fs=fixture_score,
                dirty=str(bool(dirty)).lower(),
            ),
            flush=True,
        )
        return run.info.run_id


def _depth_key(row):
    raw = row.get("max_depth", "none")
    if raw is None or str(raw).strip().lower() in ("none", ""):
        return 99
    return int(float(raw))


def _eligible(row):
    if row.get("status", "FINISHED") != "FINISHED":
        return False
    if str(row.get("git_dirty", "true")).strip().lower() == "true":
        return False
    if not row.get("data_sha"):
        return False
    if row.get("valid_cost") is None or row.get("fixture_score") is None:
        return False
    return True


def select_champion(rows):
    """Чемпион — минимальный valid_cost (не AUC); при равенстве меньший max_depth (none = 99)."""
    eligible = [row for row in rows if _eligible(row)]
    if not eligible:
        return None
    return min(eligible, key=lambda row: (float(row["valid_cost"]), _depth_key(row)))


def confirm_fixture(load_score, logged_score, tol=1e-4):
    """True, если скор фикстуры после загрузки совпал с записанным в пределах tol."""
    return abs(float(load_score) - float(logged_score)) <= tol
