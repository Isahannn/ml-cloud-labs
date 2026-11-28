from pathlib import Path

from feature import txn_sum
from layers import publish_day, read_raw
from store import connect, get_online, put_online

HERE = Path(__file__).resolve().parents[1]
RAW = HERE / "data" / "raw" / "payments.csv"
LAKE = HERE / "data" / "lake"


def main() -> None:
    frame = read_raw(RAW)
    print("Только статус ok и только события не позже момента решения.")
    rows = [
        ("4821", "2026-08-15T11:30:00", "решение: 100 + 50 = 150"),
        ("4821", "2026-08-15T23:59:00", "весь день: 150 + 200 = 350, это утечка"),
    ]
    for user_id, moment, caption in rows:
        value = txn_sum(frame, user_id, moment)
        print(f"  {user_id} @ {moment[11:16]} = {value:g}   {caption}")

    print("Три записи одного дня. Префикс dt=2026-08-15 стирается и пишется заново.")
    digests = []
    for attempt in (1, 2, 3):
        meta = publish_day("2026-08-15", RAW, LAKE)
        digests.append(meta["sha256"])
        print(f"  запуск {attempt}: sha256={meta['sha256'][:16]} rows={meta['rows']}")
    same = len(set(digests)) == 1
    print("IDEMPOTENT_OK" if same else "IDEMPOTENT_FAIL")
    print("LAYERS_OK" if same else "LAYERS_MISMATCH")
    print(f"raw:     {LAKE / 'raw/payments/dt=2026-08-15/part-0001.csv'}")
    print(f"staging: {LAKE / 'staging/payments/dt=2026-08-15/part-0001.parquet'}")
    print(f"manifest:{LAKE / 'staging/payments/dt=2026-08-15/_SUCCESS'}")

    decision = txn_sum(frame, "4821", "2026-08-15T11:30:00")
    latest = txn_sum(frame, "4821", "2026-08-15T23:59:00")
    print("ETL: сумма посчитана в коде, затем записан staging.")
    print("ELT: raw скопирован как пришёл. Сумму можно посчитать уже в хранилище.")
    print(f"Офлайн, решение 11:30: {decision:g}")
    db = LAKE / "online.sqlite"
    if db.exists():
        db.unlink()
    conn = connect(db)
    put_online(conn, "4821", latest)
    put_online(conn, "4821", latest)
    online = get_online(conn, "4821")
    print(f"Онлайн, последнее значение: {online:g}")
    print("STORE_OK" if online == latest else "STORE_FAIL")
    print(f"online:  {db}")
    from dag_tasks import run_day

    dag_value = run_day("2026-08-15", RAW, LAKE)
    print("Airflow: проверка сырья, запись staging, онлайн-полка.")
    print(f"daily_payments @ 23:59 = {dag_value:g}")
    print("DAG_OK" if dag_value == latest else "DAG_FAIL")


if __name__ == "__main__":
    main()
