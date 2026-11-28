import json
from pathlib import Path

import pyarrow.parquet as pq

from feature import txn_sum
from layers import publish_day, read_raw
from store import connect, get_online, put_online

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "payments.csv"


def test_slide_numbers():
    frame = read_raw(RAW)
    assert txn_sum(frame, "4821", "2026-08-15T11:30:00") == 150
    assert txn_sum(frame, "4821", "2026-08-15T23:59:00") == 350
    assert txn_sum(frame, "1007", "2026-08-15T10:45:00") == 20
    assert txn_sum(frame, "1007", "2026-08-15T12:00:00") == 100
    assert txn_sum(frame, "1007", "2026-08-15T23:59:00") == 105


def test_three_publishes_keep_one_digest(tmp_path):
    before = RAW.read_bytes()
    first = publish_day("2026-08-15", RAW, tmp_path)
    day = tmp_path / "staging" / "payments" / "dt=2026-08-15"
    (day / "part-0099.parquet").write_bytes(b"duplicate")
    other = tmp_path / "staging" / "payments" / "dt=2026-08-14"
    other.mkdir(parents=True)
    (other / "keep.txt").write_text("stay", encoding="utf-8")

    second = publish_day("2026-08-15", RAW, tmp_path)
    third = publish_day("2026-08-15", RAW, tmp_path)

    assert first["sha256"] == second["sha256"] == third["sha256"]
    assert first["rows"] == 8
    assert list(day.glob("part-*.parquet")) == [day / "part-0001.parquet"]
    assert (day / "_SUCCESS").read_text(encoding="utf-8") == "ok\n"
    saved = json.loads((day / "metadata.json").read_text(encoding="utf-8"))
    assert saved["sha256"] == first["sha256"]
    assert saved["compression"] == "zstd"
    assert saved["raw_step"] == "elt"
    assert saved["staging_step"] == "etl"
    raw_copy = tmp_path / "raw" / "payments" / "dt=2026-08-15" / "part-0001.csv"
    assert raw_copy.read_bytes() == before
    assert (other / "keep.txt").read_text(encoding="utf-8") == "stay"
    parquet = pq.ParquetFile(day / "part-0001.parquet")
    assert parquet.metadata.row_group(0).column(0).compression == "ZSTD"


def test_run_day_follows_the_graph(tmp_path):
    from dag_tasks import run_day

    value = run_day("2026-08-15", RAW, tmp_path)
    assert value == 350
    assert (tmp_path / "staging" / "payments" / "dt=2026-08-15" / "_SUCCESS").is_file()


def test_online_value_is_replaced_not_added(tmp_path):
    frame = read_raw(RAW)
    latest = txn_sum(frame, "4821", "2026-08-15T23:59:00")
    conn = connect(tmp_path / "online.sqlite")
    put_online(conn, "4821", latest)
    put_online(conn, "4821", latest)
    assert get_online(conn, "4821") == latest
    assert get_online(conn, "missing") is None
