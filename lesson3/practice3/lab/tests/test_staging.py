from pathlib import Path

import pyarrow.parquet as pq

from active_variant import current
from staging import read_raw, write_staging

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "orders.csv"


def test_city_code_keeps_leading_zeros():
    variant = current()
    frame = read_raw(RAW)
    assert len(frame) == 9
    city = frame.loc[frame["order_id"] == 1, "city_code"].iloc[0]
    assert city == variant["city_primary"]
    assert city.startswith("0")
    assert str(frame["event_time"].iloc[0]).startswith(variant["ds"] + "T05:30:00")


def test_parquet_is_one_zstd_group(tmp_path):
    variant = current()
    frame = read_raw(RAW)
    out = tmp_path / "part-0001.parquet"
    write_staging(frame, out)
    pf = pq.ParquetFile(out)
    assert pf.num_row_groups == 1
    schema = pf.schema_arrow
    assert "string" in str(schema.field("city_code").type)
    assert "string" in str(schema.field("event_time").type)
    assert str(schema.field("amount").type) in {"double", "float"}
    assert pf.metadata.row_group(0).column(0).compression == "ZSTD"
    stored = pf.read().column("city_code").to_pylist()
    assert variant["city_primary"] in stored
