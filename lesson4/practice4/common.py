from __future__ import annotations

import hashlib
from datetime import date

import numpy as np
import pandas as pd

SNAPSHOTS = (
    date(2026, 1, 1),
    date(2026, 2, 1),
    date(2026, 3, 1),
)

FEATURES = (
    "tenure",
    "traffic_drop",
    "had_ticket",
    "monthly_fee",
    "is_monthly",
)

FORBIDDEN = (
    "customer_id",
    "snapshot_dt",
    "churn_dt",
    "churn_reason",
    "y",
)


def generate_snapshots(n_per_month: int = 1200, seed: int = 42) -> pd.DataFrame:
    """Создаёт три воспроизводимых месячных снимка клиентов."""
    rng = np.random.default_rng(seed)
    frames: list[pd.DataFrame] = []

    for month_index, snapshot in enumerate(SNAPSHOTS):
        tenure = rng.integers(0, 72, n_per_month)
        traffic_drop = np.clip(
            rng.normal(0.16 + month_index * 0.02, 0.22, n_per_month),
            0,
            1,
        )
        had_ticket = (rng.random(n_per_month) < 0.2).astype(int)
        monthly_fee = rng.uniform(15, 90, n_per_month).round(2)
        is_monthly = (rng.random(n_per_month) < 0.58).astype(int)

        logit = (
            -2.5
            - 0.025 * tenure
            + 2.4 * traffic_drop
            + 0.9 * had_ticket
            + 1.1 * is_monthly
            + 0.006 * monthly_fee
            + month_index * 0.08
        )
        probability = 1 / (1 + np.exp(-logit))
        y = (rng.random(n_per_month) < probability).astype(int)
        days_to_churn = rng.integers(1, 31, n_per_month)
        churn_dt = [
            (pd.Timestamp(snapshot) + pd.Timedelta(days=int(days))).date()
            if target
            else pd.NaT
            for target, days in zip(y, days_to_churn)
        ]

        frames.append(
            pd.DataFrame(
                {
                    "customer_id": rng.integers(10_000, 99_999, n_per_month),
                    "snapshot_dt": snapshot,
                    "tenure": tenure,
                    "traffic_drop": traffic_drop.round(3),
                    "had_ticket": had_ticket,
                    "monthly_fee": monthly_fee,
                    "is_monthly": is_monthly,
                    "churn_dt": churn_dt,
                    "churn_reason": np.where(y == 1, "ported", None),
                    "y": y,
                }
            )
        )

    # Якорный объект для обсуждения на занятии.
    golden = pd.DataFrame(
        [
            {
                "customer_id": 7712,
                "snapshot_dt": snapshot,
                "tenure": 14,
                "traffic_drop": 0.81,
                "had_ticket": 1,
                "monthly_fee": 29.0,
                "is_monthly": 1,
                "churn_dt": date(2026, 3, 18) if snapshot.month == 3 else pd.NaT,
                "churn_reason": "ported" if snapshot.month == 3 else None,
                "y": 1 if snapshot.month == 3 else 0,
            }
            for snapshot in SNAPSHOTS
        ]
    )
    return pd.concat([*frames, golden], ignore_index=True)


def temporal_split(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Январь -> train, февраль -> valid, март -> test."""
    return {
        "train": df[df["snapshot_dt"] == SNAPSHOTS[0]].copy(),
        "valid": df[df["snapshot_dt"] == SNAPSHOTS[1]].copy(),
        "test": df[df["snapshot_dt"] == SNAPSHOTS[2]].copy(),
    }


def dataframe_sha(df: pd.DataFrame) -> str:
    """Короткий хэш содержимого и порядка колонок датасета."""
    stable = df.sort_values(["snapshot_dt", "customer_id"]).to_csv(index=False)
    return hashlib.sha256(stable.encode("utf-8")).hexdigest()[:16]
