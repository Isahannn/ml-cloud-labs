from pathlib import Path

import numpy as np
import pandas as pd

N_ROWS = 2_000
SEED = 7
OUT = Path("data/tickets.csv")
CHANNELS = ["chat", "email", "phone", "form"]
BODIES = [
    "не приходит код",
    "двойное списание",
    "кнопка серая",
    "просьба перезвонить",
    "ошибка на оплате",
    "всё заработало само",
]


def main() -> None:
    rng = np.random.default_rng(SEED)
    n = N_ROWS
    ticket_id = np.array([f"t{i:06d}" for i in rng.integers(0, 20_000, size=n)])
    days = rng.integers(1, 15, size=n)
    opened_on = np.array([f"2026-09-{int(d):02d}" for d in days])
    channel = rng.choice(CHANNELS, size=n)
    priority = rng.integers(1, 6, size=n)
    wait_min = rng.integers(0, 180, size=n)
    extra = rng.integers(0, 3, size=n)
    body = rng.choice(BODIES, size=n)
    body = np.array([text + ("!" * int(k)) for text, k in zip(body, extra)])
    is_vip = rng.random(n) < 0.05
    desk = np.array([f"{int(z):04d}" for z in rng.integers(0, 40, size=n)])

    frame = pd.DataFrame(
        {
            "ticket_id": ticket_id,
            "opened_on": opened_on,
            "channel": channel,
            "priority": priority,
            "wait_min": wait_min,
            "body": body,
            "is_vip": is_vip,
            "desk": desk,
        }
    )
    OUT.parent.mkdir(exist_ok=True)
    frame.to_csv(OUT, index=False)
    print(f"wrote {OUT} rows={len(frame)} bytes={OUT.stat().st_size}")


if __name__ == "__main__":
    main()
