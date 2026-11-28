import platform
import sys
from pathlib import Path

import pandas
import pyarrow

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from active_variant import current
from feature import order_sum
from publish import publish_day
from staging import read_raw
from dag_tasks import run_day
from store import connect, get_online, put_online
from variants import checkpoints

RAW = ROOT / "data" / "raw" / "orders.csv"
LAKE = ROOT / "data" / "lake"


def main() -> None:
    variant = current()
    print(f"Вариант {variant['id']}  ds={variant['ds']}")
    print(platform.platform())
    print(platform.python_version())
    print("pandas", pandas.__version__)
    print("pyarrow", pyarrow.__version__)

    frame = read_raw(RAW)
    failed = 0
    for client_id, moment, expected in checkpoints(variant):
        got = order_sum(frame, client_id, moment)
        ok = got == expected
        failed += not ok
        mark = "OK" if ok else "FAIL"
        print(f"{mark}  {client_id} @ {moment[11:]}  got={got!r}  expected={expected!r}")

    first = publish_day(variant["ds"], RAW, LAKE)
    second = publish_day(variant["ds"], RAW, LAKE)
    same = first["sha256"] == second["sha256"]
    failed += not same
    print(f"sha256={first['sha256']}")
    print(f"raw_step={first.get('raw_step')} staging_step={first.get('staging_step')}")
    print("IDEMPOTENT_OK" if same else "IDEMPOTENT_FAIL")
    failed += first.get("raw_step") != "elt"
    failed += first.get("staging_step") != "etl"

    decision = f"{variant['ds']}T11:30:00"
    batch = f"{variant['ds']}T12:00:00"
    offline = order_sum(frame, variant["primary"], decision)
    latest = order_sum(frame, variant["primary"], batch)
    db = LAKE / "online.sqlite"
    if db.exists():
        db.unlink()
    conn = connect(db)
    put_online(conn, variant["primary"], latest)
    put_online(conn, variant["primary"], latest)
    online = get_online(conn, variant["primary"])
    store_ok = online == latest and get_online(conn, variant["missing"]) is None
    failed += not store_ok
    print(f"офлайн {variant['primary']} @ 11:30 = {offline!r}")
    print(f"онлайн последнее @ 12:00 = {online!r}")
    print("STORE_OK" if store_ok else "STORE_FAIL")
    dag_value = run_day(variant["ds"], RAW, LAKE, variant["primary"])
    dag_ok = dag_value == latest
    failed += not dag_ok
    print("DAG_OK" if dag_ok else "DAG_FAIL")
    print("LAYERS_OK" if failed == 0 else "LAYERS_MISMATCH")


if __name__ == "__main__":
    main()
