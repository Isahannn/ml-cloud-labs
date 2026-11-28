from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
import yaml
from fastapi.testclient import TestClient

from src.audit import build_audit
from src.const import (
    FALLBACK_KM,
    FEATURES,
    FIXTURE,
    FIXTURE_ID,
    FN_COST,
    FP_COST,
    METRIC_COST,
    METRIC_FIX,
    RUN_CONST,
    RUN_LOGREG,
    RUN_TREE,
    SEED,
    THRESHOLD,
    TREE_DEPTH,
    VARIANT_ID,
)
from src.data import data_sha, fixture_frame, make_frames, write_raw
from src.metrics import valid_cost
from src.models import build_model, predict_proba_pos
from src.tracking import confirm_fixture, select_champion


def _row(**over):
    base = {
        "name": "R",
        "run_id": "run",
        "status": "FINISHED",
        "valid_cost": 100,
        "valid_auc": 0.7,
        "fixture_score": 0.4,
        "git_dirty": "false",
        "data_sha": "de4d01aa22bb",
        "max_depth": 3,
    }
    base.update(over)
    return base


def test_variant_card():
    assert 1 <= VARIANT_ID <= 15
    assert FIXTURE_ID == "O-{0}".format(SEED)
    assert set(FIXTURE) == set(FEATURES)


def test_fixture_is_not_a_valid_row():
    make_frames()
    row = fixture_frame().iloc[0]
    assert list(fixture_frame().columns) == FEATURES
    assert row["distance_km"] == FIXTURE["distance_km"]
    assert row["hour"] == FIXTURE["hour"]
    assert int(row["items"]) == int(FIXTURE["items"])
    assert FIXTURE["courier_load"] == pytest.approx(FIXTURE["courier_load"])
    assert "late" not in fixture_frame().columns


def test_time_split_and_stable_sha():
    train, valid, test = make_frames()
    assert set(train.snapshot_month) == {1}
    assert set(valid.snapshot_month) == {2}
    assert set(test.snapshot_month) == {3}
    assert data_sha(train, valid) == data_sha(train, valid)
    assert len(data_sha(train, valid)) == 12


def test_cost_on_paper():
    y = np.array([1, 1, 1, 0, 0, 0, 0])
    p = np.array([0.10, 0.20, 0.90, 0.80, 0.70, 0.50, 0.10])
    y_hat = (p >= THRESHOLD).astype(int)
    fp = int(((y_hat == 1) & (y == 0)).sum())
    fn = int(((y_hat == 0) & (y == 1)).sum())
    cost, got_fp, got_fn = valid_cost(y, p, threshold=THRESHOLD)
    assert (got_fp, got_fn, cost) == (fp, fn, fp * FP_COST + fn * FN_COST)


def test_select_champion_prefers_cost_not_auc():
    rows = [
        _row(name="high-auc", valid_auc=0.91, valid_cost=540, max_depth=6, run_id="a"),
        _row(name="low-cost", valid_auc=0.84, valid_cost=410, max_depth=3, run_id="b"),
        _row(name="dirty-cheap", valid_auc=0.80, valid_cost=390, git_dirty="true", run_id="c"),
        _row(name="no-sha", valid_cost=300, data_sha="", run_id="d"),
        _row(name="failed", valid_cost=10, status="FAILED", run_id="e"),
    ]
    assert select_champion(rows)["name"] == "low-cost"


def test_select_champion_tie_smaller_depth():
    rows = [
        _row(name="deep", valid_cost=100, max_depth=6, run_id="1"),
        _row(name="shallow", valid_cost=100, max_depth=3, run_id="2"),
        _row(name="const", valid_cost=100, max_depth="none", run_id="3"),
    ]
    assert select_champion(rows)["name"] == "shallow"


def test_confirm_fixture_tolerance():
    assert confirm_fixture(0.50, 0.50005)
    assert not confirm_fixture(0.50, 0.5002)


def test_row_vector_follows_column_names():
    from rules import row_vector

    payload = {name: FIXTURE[name] for name in reversed(FEATURES)}
    assert row_vector(payload, FEATURES) == [FIXTURE[name] for name in FEATURES]


def test_prepare_holds_out_march(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("params.yaml").write_text(Path(__file__).resolve().parents[1].joinpath("params.yaml").read_text())
    write_raw("data/raw/orders.parquet")
    from src.prepare import main

    main()
    train = pd.read_parquet("data/prepared/train.parquet")
    valid = pd.read_parquet("data/prepared/valid.parquet")
    assert set(train.snapshot_month) == {1}
    assert set(valid.snapshot_month) == {2}
    assert Path("data/prepared/seed.txt").read_text() == str(SEED)


def test_train_stage_depth(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = Path(__file__).resolve().parents[1]
    Path("params.yaml").write_text((root / "params.yaml").read_text())
    write_raw("data/raw/orders.parquet")
    from src.prepare import main as prepare_main
    from src.train_stage import main as train_main

    prepare_main()
    train_main()
    model = joblib.load("models/delay.pkl")
    assert model.max_depth == TREE_DEPTH


def test_dvc_yaml_graph():
    doc = yaml.safe_load(Path(__file__).resolve().parents[1].joinpath("dvc.yaml").read_text())
    stages = doc["stages"]
    assert list(stages) == ["prepare", "train"]
    assert "data/raw/orders.parquet" in stages["prepare"]["deps"]
    assert "prepare.seed" in stages["prepare"]["params"]
    assert "train.max_depth" in stages["train"]["params"]
    assert "data/prepared" in stages["train"]["deps"]
    assert "data/raw/orders.parquet" not in stages["train"]["deps"]
    assert "data/" not in stages["train"]["deps"]
    assert "data/" not in stages["prepare"]["deps"]


def test_log_run_roundtrip(tmp_path, monkeypatch):
    import mlflow

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MLFLOW_TRACKING_URI", "sqlite:///{0}/mlflow.db".format(tmp_path))
    monkeypatch.setattr("src.tracking.git_info", lambda: ("cafe123", False))
    from src.tracking import log_run

    train_df, valid_df, _ = make_frames(n_each=80)
    cfg = {"name": RUN_TREE, "family": "tree", "max_depth": TREE_DEPTH}
    run_id = log_run(cfg, train_df, valid_df, data_sha(train_df, valid_df))
    loaded = mlflow.sklearn.load_model("runs:/{0}/model".format(run_id))
    got = float(predict_proba_pos(loaded, fixture_frame())[0])
    client = mlflow.MlflowClient()
    run = client.get_run(run_id)
    assert got == pytest.approx(run.data.metrics[METRIC_FIX], abs=1e-6)
    assert METRIC_COST in run.data.metrics
    assert "test_auc" not in run.data.metrics
    assert run.data.tags["git_sha"] == "cafe123"
    assert run.data.tags["git_dirty"] == "false"
    assert run.data.tags["owner_metric"] == "valid_cost"
    assert run.data.tags["fixture"] == FIXTURE_ID
    assert run.data.params["split"] == "time_q1"


def _payload(**over):
    body = {"request_id": "req-19f2"}
    body.update(FIXTURE)
    body.update(over)
    return body


def _write_bundle(path):
    from src.bundle import make_bundle

    train_df, _, _ = make_frames(n_each=80)
    model = build_model("tree", 3)
    model.fit(train_df[FEATURES], train_df["late"])
    score = float(predict_proba_pos(model, fixture_frame())[0])
    bundle = make_bundle(model, score, "run-demo", "de4d01aa22bb")
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path)
    return bundle


@pytest.fixture()
def client(tmp_path, monkeypatch):
    path = tmp_path / "champion.joblib"
    bundle = _write_bundle(path)
    monkeypatch.setenv("MODEL_PATH", str(path))
    from app import build_app

    with TestClient(build_app()) as test_client:
        yield test_client, bundle


@pytest.fixture()
def client_no_model(tmp_path, monkeypatch):
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "missing.joblib"))
    from app import build_app

    with TestClient(build_app()) as test_client:
        yield test_client


def test_score_matches_bundle(client):
    test_client, bundle = client
    response = test_client.post("/v1/score", json=_payload())
    assert response.status_code == 200
    body = response.json()
    assert body["request_id"] == "req-19f2"
    assert body["score"] == pytest.approx(bundle["fixture_score"], abs=1e-6)
    assert body["fallback"] is False
    assert body["model_digest"] == bundle["digest"]
    assert body["decision"] in {"allow", "step-up", "deny"}
    assert "champion" not in response.text


def test_shuffled_keys_same_score(client):
    test_client, bundle = client
    body = _payload()
    shuffled = {key: body[key] for key in reversed(list(body))}
    response = test_client.post("/v1/score", json=shuffled)
    assert response.status_code == 200
    assert response.json()["score"] == pytest.approx(bundle["fixture_score"], abs=1e-6)


def test_hour_25_is_422(client):
    test_client, _ = client
    assert test_client.post("/v1/score", json=_payload(hour=25)).status_code == 422


def test_extra_field_forbidden(client):
    test_client, _ = client
    body = _payload()
    body["card_pan"] = "4111111111111111"
    assert test_client.post("/v1/score", json=body).status_code == 422


def test_health_ok(client):
    test_client, bundle = client
    response = test_client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["model_digest"] == bundle["digest"]


def test_health_503_without_bundle(client_no_model):
    assert client_no_model.get("/healthz").status_code == 503


def test_fallback_short_distance(client_no_model):
    response = client_no_model.post("/v1/score", json=_payload(distance_km=FALLBACK_KM - 1))
    assert response.status_code == 200
    body = response.json()
    assert body["fallback"] is True
    assert body["decision"] == "allow"
    assert body["score"] == -1.0
    assert body["model_digest"] == "rules-v1"


def test_fallback_long_distance(client_no_model):
    response = client_no_model.post("/v1/score", json=_payload(distance_km=FALLBACK_KM + 5))
    assert response.status_code == 200
    body = response.json()
    assert body["decision"] == "step-up"
    assert body["fallback"] is True
    assert body["score"] == -1.0


def test_audit_model_lineage():
    response = {
        "request_id": "req-19f2",
        "model_digest": "c0ffee123456",
        "decision": "allow",
        "fallback": False,
        "score": 0.2,
    }
    bundle = {"digest": "c0ffee123456", "run_id": "run-1", "data_sha": "de4d01aa22bb"}
    card = build_audit(response, bundle)
    assert card["lineage_complete"] is True
    assert card["run_id"] == "run-1"
    assert card["data_sha"] == "de4d01aa22bb"
    assert card["owner_metric"] == "valid_cost"
    assert card["fallback"] is False


def test_audit_fallback_drops_lineage_even_if_bundle_present():
    response = {
        "request_id": "req-19f2",
        "model_digest": "rules-v1",
        "decision": "allow",
        "fallback": True,
        "score": -1.0,
    }
    bundle = {"digest": "c0ffee123456", "run_id": "run-1", "data_sha": "de4d01aa22bb"}
    card = build_audit(response, bundle)
    assert card["run_id"] is None
    assert card["data_sha"] is None
    assert card["owner_metric"] is None
    assert card["lineage_complete"] is False
    assert "champion" not in str(card)


def test_promote_writes_bundle(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MLFLOW_TRACKING_URI", "sqlite:///{0}/mlflow.db".format(tmp_path))
    monkeypatch.setattr("src.tracking.git_info", lambda: ("cafe123", False))
    from src.tracking import log_run
    import promote

    train_df, valid_df, _ = make_frames(n_each=80)
    sha = data_sha(train_df, valid_df)
    for cfg in (
        {"name": RUN_CONST, "family": "const", "max_depth": None},
        {"name": RUN_LOGREG, "family": "logreg", "max_depth": None},
        {"name": RUN_TREE, "family": "tree", "max_depth": TREE_DEPTH},
    ):
        log_run(cfg, train_df, valid_df, sha)
    promote.main()
    assert Path("artifacts/champion.joblib").is_file()
    bundle = joblib.load("artifacts/champion.joblib")
    assert bundle["data_sha"] == sha
    assert bundle["owner_metric"] == "valid_cost"
    loaded = predict_proba_pos(bundle["model"], fixture_frame())[0]
    assert loaded == pytest.approx(bundle["fixture_score"], abs=1e-6)
