from __future__ import annotations

import platform
from datetime import datetime, timezone
from typing import Any, Iterable

import numpy as np
import pandas as pd
import sklearn

from common import FEATURES

# Вариант 2 «Музыкальная подписка»: пропуск ушедшего клиента дороже лишнего предложения.
COST_FN = 72
COST_FP = 9


def prepare_xy(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    # Берём только разрешённые признаки по списку FEATURES; ID, дата снимка,
    # churn_dt и churn_reason (поля из будущего) в X не попадают.
    missing = [name for name in FEATURES if name not in frame.columns]
    if missing:
        raise KeyError(f"Нет признаков: {missing}")
    if "y" not in frame.columns:
        raise KeyError("Нет целевой колонки y")
    X = frame.loc[:, list(FEATURES)].copy()
    y = frame["y"].astype(int).copy()
    return X, y


def campaign_cost(
    y_true: Iterable[int],
    probabilities: Iterable[float],
    threshold: float,
) -> int:
    # Вероятность, равная порогу, относится к положительному прогнозу.
    if not 0.0 <= float(threshold) <= 1.0:
        raise ValueError("threshold должен быть в диапазоне [0, 1]")
    y = np.asarray(list(y_true), dtype=int)
    p = np.asarray(list(probabilities), dtype=float)
    if y.shape != p.shape:
        raise ValueError("y_true и probabilities должны быть одной длины")
    predicted = p >= threshold
    fn = int(((y == 1) & ~predicted).sum())
    fp = int(((y == 0) & predicted).sum())
    return fn * COST_FN + fp * COST_FP


def choose_threshold(
    y_valid: Iterable[int],
    p_valid: Iterable[float],
    grid: Iterable[float] | None = None,
) -> tuple[float, dict[float, int]]:
    # Сетка по умолчанию 0.20..0.70 с шагом 0.02 (26 точек).
    # При равенстве стоимости выбирается меньший порог.
    y = list(y_valid)
    p = list(p_valid)
    if grid is None:
        grid = np.round(np.arange(0.20, 0.70 + 1e-9, 0.02), 2)
    costs = {
        round(float(t), 2): campaign_cost(y, p, float(t)) for t in grid
    }
    if not costs:
        raise ValueError("Пустая сетка порогов")
    best = min(costs, key=lambda t: (costs[t], t))
    return best, costs


def estimate_table_memory_gb(
    rows: int,
    columns: int,
    bytes_per_value: int = 4,
    overhead: float = 5.0,
) -> float:
    # rows × columns × байт на значение × запас на копии при обучении, в ГиБ.
    for name, value in {
        "rows": rows,
        "columns": columns,
        "bytes_per_value": bytes_per_value,
        "overhead": overhead,
    }.items():
        if value <= 0:
            raise ValueError(f"{name} должен быть положительным")
    return rows * columns * bytes_per_value * overhead / 1024**3


def build_passport(
    *,
    run_id: str,
    data_sha: str,
    model_name: str,
    threshold: float,
    metrics: dict[str, Any],
    resource_plan: dict[str, Any],
) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "sklearn": sklearn.__version__,
        "data_sha": data_sha,
        "features": list(FEATURES),
        "model": model_name,
        "threshold": float(threshold),
        "cost_matrix": {"fn": COST_FN, "fp": COST_FP},
        "split": {"train": "2026-01", "valid": "2026-02", "test": "2026-03"},
        "metrics": metrics,
        "resource_plan": resource_plan,
    }
