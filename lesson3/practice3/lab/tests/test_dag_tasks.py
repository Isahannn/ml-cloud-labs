from pathlib import Path

import pytest

from active_variant import current
from dag_tasks import run_day, sense_raw
from variants import at, grade_key

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "orders.csv"


def test_missing_raw_is_an_error(tmp_path):
    missing = tmp_path / "no.csv"
    with pytest.raises(FileNotFoundError):
        sense_raw("2026-08-15", missing)


def test_run_day_writes_staging_and_online(tmp_path):
    variant = current()
    root = tmp_path / "lake"
    value = run_day(variant["ds"], RAW, root, variant["primary"])
    day = root / "staging" / "orders" / f"dt={variant['ds']}"
    expected = grade_key(variant, variant["primary"], at(variant, 12, 0))
    assert (day / "_SUCCESS").read_text(encoding="utf-8") == "ok\n"
    assert value == expected

    from store import connect, get_online

    conn = connect(root / "online.sqlite")
    assert get_online(conn, variant["primary"]) == expected


def test_dag_file_keeps_task_order():
    text = Path(__file__).resolve().parents[1].joinpath("dags", "daily_orders.py").read_text(
        encoding="utf-8"
    )
    assert "to_online(to_staging(sense_raw()))" in text
    assert "catchup=False" in text
