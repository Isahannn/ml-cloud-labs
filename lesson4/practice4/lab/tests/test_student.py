from datetime import datetime
import inspect

import pandas as pd
import pytest

from common import FEATURES, FORBIDDEN, generate_snapshots, temporal_split


def test_prepare_xy_has_only_allowed_features(implementation):
    frame = temporal_split(generate_snapshots(n_per_month=20))["train"]
    X, y = implementation.prepare_xy(frame)
    assert tuple(X.columns) == FEATURES
    assert not set(FORBIDDEN) & set(X.columns)
    assert len(X) == len(y) == len(frame)
    assert pd.api.types.is_integer_dtype(y)


def test_prepare_xy_returns_copies(implementation):
    frame = temporal_split(generate_snapshots(n_per_month=10))["train"]
    X, y = implementation.prepare_xy(frame)
    X.iloc[0, 0] = -999
    y.iloc[0] = 9
    assert frame.iloc[0]["tenure"] != -999
    assert frame.iloc[0]["y"] != 9


def test_campaign_cost_and_equal_threshold(implementation):
    y = [1, 1, 0, 0]
    probabilities = [0.9, 0.49, 0.50, 0.1]
    # threshold=0.50: один FN и один FP.
    expected = implementation.COST_FN + implementation.COST_FP
    assert implementation.campaign_cost(y, probabilities, 0.50) == expected


def test_campaign_cost_validates_input(implementation):
    with pytest.raises(ValueError):
        implementation.campaign_cost([1], [0.5], 1.5)
    with pytest.raises(ValueError):
        implementation.campaign_cost([1, 0], [0.5], 0.5)


def test_choose_threshold_uses_cost_and_lower_tie(implementation):
    threshold, costs = implementation.choose_threshold(
        [0, 0],
        [0.1, 0.1],
        grid=[0.2, 0.3],
    )
    assert costs == {0.2: 0, 0.3: 0}
    assert threshold == 0.2


def test_default_threshold_grid_and_signature(implementation):
    threshold, costs = implementation.choose_threshold([1, 0], [0.9, 0.1])
    assert len(costs) == 26
    assert min(costs) == 0.2
    assert max(costs) == 0.7
    assert threshold in costs
    parameters = set(inspect.signature(implementation.choose_threshold).parameters)
    assert "y_test" not in parameters
    assert "p_test" not in parameters


def test_memory_estimate_and_validation(implementation):
    result = implementation.estimate_table_memory_gb(
        2_000_000,
        80,
        bytes_per_value=4,
        overhead=5,
    )
    expected = 2_000_000 * 80 * 4 * 5 / 1024**3
    assert result == pytest.approx(expected)
    with pytest.raises(ValueError):
        implementation.estimate_table_memory_gb(0, 80)


def test_passport_contract(implementation):
    passport = implementation.build_passport(
        run_id="test-run",
        data_sha="abc123",
        model_name="logreg",
        threshold=0.42,
        metrics={"validation": {}, "test_once": {"cost": 100}},
        resource_plan={"runtime": "single CPU node"},
    )
    required = {
        "run_id",
        "created_at_utc",
        "python",
        "sklearn",
        "data_sha",
        "features",
        "model",
        "threshold",
        "cost_matrix",
        "split",
        "metrics",
        "resource_plan",
    }
    assert required <= set(passport)
    assert passport["features"] == list(FEATURES)
    assert passport["cost_matrix"] == {
        "fn": implementation.COST_FN,
        "fp": implementation.COST_FP,
    }
    assert passport["split"] == {
        "train": "2026-01",
        "valid": "2026-02",
        "test": "2026-03",
    }
    assert passport["metrics"]["test_once"]["cost"] == 100
    created = datetime.fromisoformat(passport["created_at_utc"])
    assert created.tzinfo is not None
