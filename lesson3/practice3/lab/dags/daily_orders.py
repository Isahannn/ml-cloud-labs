"""Граф Airflow для дня заказов.

Планировщик на паре не запускают. Те же три шага вызывает run_day,
её и проверяет pytest. Если Airflow установлен, этот файл можно положить в dags.
"""

import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from dag_tasks import sense_raw as check_raw
from dag_tasks import to_online as put_latest
from dag_tasks import to_staging as build_staging

try:
    from airflow.decorators import dag, task
except ImportError:  # на паре пакет не обязателен
    def dag(**kwargs):
        def wrap(fn):
            return fn
        return wrap

    def task(fn):
        return fn


RAW = ROOT / "data" / "raw" / "orders.csv"
LAKE = ROOT / "data" / "lake"


@dag(
    dag_id="daily_orders",
    schedule="0 3 * * *",
    start_date=datetime(2026, 8, 1),
    catchup=False,
    max_active_runs=1,
    tags=["ml-course"],
)
def daily_orders():
    @task
    def sense_raw(ds: str = None) -> str:
        return check_raw(ds, RAW)

    @task
    def to_staging(ds: str) -> str:
        return build_staging(ds, RAW, LAKE)

    @task
    def to_online(ds: str) -> str:
        from active_variant import current

        put_latest(ds, RAW, LAKE, current()["primary"])
        return ds

    to_online(to_staging(sense_raw()))


daily_orders()
