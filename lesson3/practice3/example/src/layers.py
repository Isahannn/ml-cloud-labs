import hashlib
import json
import shutil
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

DTYPES = {
    "user_id": "string",
    "event_time": "string",
    "amount": "float64",
    "status": "string",
}


def read_raw(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=DTYPES)


def write_staging(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(frame, preserve_index=False)
    pq.write_table(table, path, compression="zstd", row_group_size=64_000)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _replace_day(day: Path) -> None:
    if day.exists():
        shutil.rmtree(day)
    day.mkdir(parents=True)


def publish_day(ds: str, raw_path: Path, root: Path) -> dict:
    """Положить день ds. Повтор стирает только этот день и пишет его заново."""
    raw_day = Path(root) / "raw" / "payments" / f"dt={ds}"
    stg_day = Path(root) / "staging" / "payments" / f"dt={ds}"
    _replace_day(raw_day)
    _replace_day(stg_day)

    shutil.copyfile(raw_path, raw_day / "part-0001.csv")
    frame = read_raw(raw_path)
    parquet = stg_day / "part-0001.parquet"
    write_staging(frame, parquet)

    meta = {
        "layer": "staging",
        "dt": ds,
        "rows": int(len(frame)),
        "sha256": _sha256(parquet),
        "compression": "zstd",
        "feature": "txn_sum_asof",
        "raw_step": "elt",
        "staging_step": "etl",
    }
    (stg_day / "metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (stg_day / "_SUCCESS").write_text("ok\n", encoding="utf-8")
    return meta
