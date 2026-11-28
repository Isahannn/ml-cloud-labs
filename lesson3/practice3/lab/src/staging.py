from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

DTYPES = {
    "order_id": "int64",
    "client_id": "string",
    "event_time": "string",
    "amount": "float64",
    "status": "string",
    "city_code": "string",
}


def read_raw(path: Path) -> pd.DataFrame:
    """Прочитать CSV с DTYPES.

    city_code остаётся строкой: 000210, не 210.
    event_time остаётся текстом 2026-08-15T05:30:00.
    """
    return pd.read_csv(path, dtype=DTYPES)


def write_staging(frame: pd.DataFrame, path: Path) -> None:
    """Записать один Parquet.

    Сжатие zstd, row_group_size=64000, индекс pandas в файл не класть.
    Каталог для path создать, если его нет.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(frame, preserve_index=False)
    pq.write_table(table, path, compression="zstd", row_group_size=64000)
