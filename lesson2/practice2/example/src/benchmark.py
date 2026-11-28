import statistics
import sys
import time
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

COLS = ["priority", "channel", "wait_min"]
CSV_PATH = Path("data/local/raw.csv")
PARQ_PATH = Path("data/local/stg.parquet")
DTYPES = {"priority": "int64", "channel": "string", "wait_min": "int64"}


def timed(fn, n=3):
    fn()
    samples = []
    for _ in range(n):
        t0 = time.perf_counter()
        fn()
        samples.append(time.perf_counter() - t0)
    return samples


def read_csv():
    return pd.read_csv(CSV_PATH, usecols=COLS, dtype=DTYPES)


def read_parquet():
    return pq.read_table(PARQ_PATH, columns=COLS).to_pandas()


def main() -> None:
    if not CSV_PATH.exists() or not PARQ_PATH.exists():
        sys.exit("сначала upload_layers.py — нужны data/local/raw.csv и stg.parquet")

    pf = pq.ParquetFile(PARQ_PATH)
    print("schema:")
    print(pf.schema_arrow)
    print(f"row_groups={pf.num_row_groups}")
    print(f"csv_bytes={CSV_PATH.stat().st_size}")
    print(f"parquet_bytes={PARQ_PATH.stat().st_size}")
    print(f"columns={COLS}")

    csv_s = timed(read_csv)
    parq_s = timed(read_parquet)
    csv_n = len(read_csv())
    parq_n = len(read_parquet())
    print(f"rows csv={csv_n} parquet={parq_n}")
    print(f"csv_s={csv_s} median={statistics.median(csv_s):.4f}")
    print(f"parquet_s={parq_s} median={statistics.median(parq_s):.4f}")


if __name__ == "__main__":
    main()
