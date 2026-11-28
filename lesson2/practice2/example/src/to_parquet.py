import json
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

SRC = Path("data/tickets.csv")
DST = Path("data/tickets.parquet")
META = Path("data/metadata.json")

DTYPES = {
    "ticket_id": "string",
    "opened_on": "string",
    "channel": "string",
    "priority": "int64",
    "wait_min": "int64",
    "body": "string",
    "is_vip": "boolean",
    "desk": "string",
}


def main() -> None:
    frame = pd.read_csv(SRC, dtype=DTYPES)
    table = pa.Table.from_pandas(frame, preserve_index=False)
    pq.write_table(table, DST, compression="zstd", row_group_size=1_000)
    pf = pq.ParquetFile(DST)
    print(pf.schema_arrow)
    print(f"row_groups={pf.num_row_groups}")
    print(f"wrote {DST} bytes={DST.stat().st_size}")

    meta = {
        "dataset": "tickets",
        "layer": "staging",
        "dt": "2026-09-01",
        "columns": [
            {"name": name, "type": str(DTYPES[name]), "nullable": False}
            for name in DTYPES
        ],
        "rows": int(len(frame)),
        "compression": "zstd",
        "row_group_size": 1000,
        "source_local": str(SRC),
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {META}")


if __name__ == "__main__":
    main()
