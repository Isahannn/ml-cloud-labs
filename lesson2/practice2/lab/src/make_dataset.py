import argparse
from pathlib import Path

import numpy as np
import pandas as pd

N_ROWS = 40_000
SEED = 42
HUBS = ["Минск", "Гомель", "Брест", "Гродно", "Витебск", "Могилёв"]
NOTES = [
    "ок",
    "пробка у хаба",
    "клиент не вышел",
    "дождь",
    "всё по слоту",
    "поломка сумки",
]


def build_frame(n_rows: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = n_rows
    courier_id = np.array([f"c{i:06d}" for i in rng.integers(0, 8_000, size=n)])
    days = rng.integers(1, 15, size=n)
    shift_date = np.array([f"2026-10-{int(d):02d}" for d in days])
    hub = rng.choice(HUBS, size=n)
    stops = rng.integers(5, 40, size=n)
    km = rng.integers(3, 80, size=n)
    extra = rng.integers(0, 3, size=n)
    note = rng.choice(NOTES, size=n)
    note = np.array([text + ("!" * int(k)) for text, k in zip(note, extra)])
    night = rng.random(n) < 0.22
    zone = np.array([f"{int(z):04d}" for z in rng.integers(0, 80, size=n)])
    return pd.DataFrame(
        {
            "courier_id": courier_id,
            "shift_date": shift_date,
            "hub": hub,
            "stops": stops,
            "km": km,
            "note": note,
            "night": night,
            "zone": zone,
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=N_ROWS)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--out", type=Path, default=Path("data/shifts.csv"))
    args = parser.parse_args()
    frame = build_frame(args.rows, args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.out, index=False)
    print(
        f"wrote {args.out} rows={len(frame)} bytes={args.out.stat().st_size} seed={args.seed}"
    )


if __name__ == "__main__":
    main()
