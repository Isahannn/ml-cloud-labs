"""Витрина из staging Parquet, не из CSV.

Вариант 2: зоны, ведущие нули. Группировка по zone, без фильтра.
python show_variant.py 2
"""

import argparse
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

READ_COLUMNS = ["zone", "stops", "km", "night"]
COLUMNS = [
    ("zone", "string"),
    ("n_shifts", "int64"),
    ("mean_km", "double"),
    ("sum_stops", "int64"),
    ("night_share", "double"),
]


def build_summary(
    staging_parquet: Path,
    out_parquet: Path,
    out_meta: Path,
    day: str,
) -> None:
    """Parquet со сжатием zstd и metadata.json: layer=features, dt=day.

    В metadata перечислите колонки своего варианта и число строк витрины.
    Колонку note не читайте.
    """
    frame = pq.read_table(staging_parquet, columns=READ_COLUMNS).to_pandas()
    frame["zone"] = frame["zone"].astype("string")
    frame["night"] = frame["night"].astype("bool")

    summary = (
        frame.groupby("zone", sort=True)
        .agg(
            n_shifts=("zone", "size"),
            mean_km=("km", "mean"),
            sum_stops=("stops", "sum"),
            night_share=("night", "mean"),
        )
        .reset_index()
    )
    summary["zone"] = summary["zone"].astype("string")
    summary["n_shifts"] = summary["n_shifts"].astype("int64")
    summary["sum_stops"] = summary["sum_stops"].astype("int64")
    summary["mean_km"] = summary["mean_km"].astype("float64")
    summary["night_share"] = summary["night_share"].astype("float64")

    table = pa.Table.from_pandas(summary, preserve_index=False)
    out_parquet.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, out_parquet, compression="zstd")

    payload = {
        "dataset": "shifts",
        "layer": "features",
        "dt": day,
        "group_by": "zone",
        "columns": [{"name": name, "type": dtype} for name, dtype in COLUMNS],
        "rows": int(len(summary)),
        "compression": "zstd",
        "source_parquet": str(staging_parquet),
    }
    out_meta.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"features dt={day} path={out_parquet} rows={len(summary)}")
    print(f"zone sample={summary['zone'].head(3).tolist()} dtype={summary['zone'].dtype}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=Path("data/shifts.parquet"))
    parser.add_argument("--dst", type=Path, default=Path("data/features-day1.parquet"))
    parser.add_argument("--meta", type=Path, default=Path("data/features-day1.json"))
    parser.add_argument("--day", default="2026-10-02")
    args = parser.parse_args()
    build_summary(args.src, args.dst, args.meta, args.day)


if __name__ == "__main__":
    main()
