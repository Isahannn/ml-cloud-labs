import pandas as pd

WINDOW = pd.Timedelta(hours=6)


def order_sum(frame: pd.DataFrame, client_id: str, as_of: str):
    """Сумма amount по карточке order_sum_6h.

    Окно (as_of − 6 часов; as_of]: левая граница не входит, правая входит.
    Статус только delivered.
    client_id нет в frame → None.
    Клиент есть, подходящих строк нет → 0.0.
    as_of приходит аргументом. datetime.now() не вызывать.
    """
    rows = frame[frame["client_id"] == str(client_id)]
    if rows.empty:
        return None
    moment = pd.Timestamp(as_of)
    start = moment - WINDOW
    times = pd.to_datetime(rows["event_time"])
    mask = (rows["status"] == "delivered") & (times > start) & (times <= moment)
    return float(rows.loc[mask, "amount"].sum())
