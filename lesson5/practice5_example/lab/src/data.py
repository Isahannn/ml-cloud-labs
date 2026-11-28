import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from .const import FEATURES, FIXTURE, N_EACH, RAW_PATH, SEED


def _make_month(n, month, seed):
    rng = np.random.default_rng(seed + month)
    distance = rng.uniform(1, 30, size=n).round(2)
    hour = rng.integers(0, 24, size=n)
    items = rng.integers(1, 8, size=n)
    rain = rng.integers(0, 2, size=n)
    load = rng.uniform(0, 1, size=n).round(3)
    # month не входит в признаки: срез — это split, а не сигнал модели
    z = 0.05 * distance + 0.35 * rain + 0.9 * load + 0.08 * (items - 1) - 1.4
    p = 1 / (1 + np.exp(-z))
    late = (rng.random(n) < p).astype(int)
    return pd.DataFrame(
        {
            "distance_km": distance,
            "hour": hour,
            "items": items,
            "rain": rain,
            "courier_load": load,
            "snapshot_month": month,
            "late": late,
        }
    )


def make_frames(n_each=None, seed=None):
    if n_each is None:
        n_each = N_EACH
    if seed is None:
        seed = SEED
    train = _make_month(n_each, 1, seed)
    valid = _make_month(n_each, 2, seed)
    test = _make_month(n_each, 3, seed)
    return train, valid, test


def fixture_frame():
    return pd.DataFrame([FIXTURE], columns=FEATURES)


def data_sha(train, valid):
    payload = pd.concat([train, valid], ignore_index=True)[FEATURES + ["late"]]
    raw = payload.to_csv(index=False).encode()
    return hashlib.sha256(raw).hexdigest()[:12]


def split_xy(df):
    return df[FEATURES], df["late"]


def write_raw(path=None, n_each=None):
    if n_each is None:
        n_each = N_EACH
    path = Path(path or RAW_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    train, valid, test = make_frames(n_each=n_each)
    frame = pd.concat([train, valid, test], ignore_index=True)
    frame.to_parquet(path, index=False)
    return path
