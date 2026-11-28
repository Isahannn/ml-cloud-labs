import hashlib
import json
from pathlib import Path

from active_variant import current
from publish import publish_day

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "orders.csv"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_source_file_is_not_rewritten(tmp_path):
    variant = current()
    before = RAW.read_bytes()
    publish_day(variant["ds"], RAW, tmp_path)
    assert RAW.read_bytes() == before


def test_two_keys_manifest_and_digest(tmp_path):
    variant = current()
    ds = variant["ds"]
    meta = publish_day(ds, RAW, tmp_path)
    day = tmp_path / "staging" / "orders" / f"dt={ds}"
    parquet = day / "part-0001.parquet"
    raw_copy = tmp_path / "raw" / "orders" / f"dt={ds}" / "part-0001.csv"

    assert raw_copy.read_bytes() == RAW.read_bytes()
    assert (day / "_SUCCESS").read_text(encoding="utf-8") == "ok\n"
    saved = json.loads((day / "metadata.json").read_text(encoding="utf-8"))
    assert saved["layer"] == "staging"
    assert saved["dt"] == ds
    assert saved["rows"] == 9
    assert saved["compression"] == "zstd"
    assert saved["raw_step"] == "elt"
    assert saved["staging_step"] == "etl"
    assert saved["sha256"] == _sha(parquet)
    assert meta["sha256"] == saved["sha256"]


def test_rewrite_replaces_only_this_day(tmp_path):
    ds = current()["ds"]
    first = publish_day(ds, RAW, tmp_path)
    day = tmp_path / "staging" / "orders" / f"dt={ds}"
    (day / "part-0002.parquet").write_bytes(b"extra")
    other = tmp_path / "staging" / "orders" / "dt=2026-01-01"
    other.mkdir(parents=True)
    (other / "keep.txt").write_text("stay", encoding="utf-8")
    raw_other = tmp_path / "raw" / "orders" / "dt=2026-01-01"
    raw_other.mkdir(parents=True)
    (raw_other / "keep.txt").write_text("stay", encoding="utf-8")

    second = publish_day(ds, RAW, tmp_path)

    assert second["sha256"] == first["sha256"]
    assert not (day / "part-0002.parquet").exists()
    assert list(day.glob("part-*.parquet")) == [day / "part-0001.parquet"]
    assert (other / "keep.txt").read_text(encoding="utf-8") == "stay"
    assert (raw_other / "keep.txt").read_text(encoding="utf-8") == "stay"
