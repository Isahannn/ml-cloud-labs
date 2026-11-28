from pathlib import Path

from feature import txn_sum
from layers import publish_day, read_raw
from store import connect, put_online


def sense_raw(ds: str, raw_path: Path) -> str:
    if not Path(raw_path).is_file():
        raise FileNotFoundError(raw_path)
    return ds


def to_staging(ds: str, raw_path: Path, root: Path) -> str:
    publish_day(ds, raw_path, root)
    return ds


def to_online(ds: str, raw_path: Path, root: Path):
    frame = read_raw(raw_path)
    value = txn_sum(frame, "4821", f"{ds}T23:59:00")
    conn = connect(Path(root) / "online.sqlite")
    put_online(conn, "4821", value)
    return value


def run_day(ds: str, raw_path: Path, root: Path):
    sense_raw(ds, raw_path)
    to_staging(ds, raw_path, root)
    return to_online(ds, raw_path, root)
