import argparse
import json
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

DTYPES = {
    "courier_id": "string",
    "shift_date": "string",
    "hub": "string",
    "stops": "int64",
    "km": "int64",
    "note": "string",
    "night": "boolean",
    "zone": "string",
}


def convert(src: Path, dst: Path, meta: Path, ingest_day: str) -> None:
    frame = pd.read_csv(src, dtype=DTYPES)
    table = pa.Table.from_pandas(frame, preserve_index=False)
    dst.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, dst, compression="zstd", row_group_size=10_000)
    pf = pq.ParquetFile(dst)
    print(pf.schema_arrow)
    print(f"row_groups={pf.num_row_groups}")
    print(f"wrote {dst} bytes={dst.stat().st_size}")
    payload = {
        "dataset": "shifts",
        "layer": "staging",
        "dt": ingest_day,
        "columns": [
            {"name": name, "type": str(DTYPES[name]), "nullable": False}
            for name in DTYPES
        ],
        "rows": int(len(frame)),
        "compression": "zstd",
        "row_group_size": 10000,
        "source_local": str(src),
    }
    meta.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {meta}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=Path("data/shifts.csv"))
    parser.add_argument("--dst", type=Path, default=Path("data/shifts.parquet"))
    parser.add_argument("--meta", type=Path, default=Path("data/metadata.json"))
    parser.add_argument("--ingest-day", default="2026-10-02")
    args = parser.parse_args()
    convert(args.src, args.dst, args.meta, args.ingest_day)


if __name__ == "__main__":
    main()
