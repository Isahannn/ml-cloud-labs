from datetime import datetime

import pandas as pd


def txn_sum(frame: pd.DataFrame, user_id: str, as_of: str) -> float:
    """Сумма оплат со статусом ok не позже as_of.

    hold не входит. Оплата после as_of не входит.
    as_of передаётся снаружи, часы компьютера не читаются.
    """
    moment = datetime.strptime(as_of, "%Y-%m-%dT%H:%M:%S")
    total = 0.0
    for _, row in frame.iterrows():
        if str(row["user_id"]) != str(user_id):
            continue
        if row["status"] != "ok":
            continue
        paid_at = datetime.strptime(str(row["event_time"]), "%Y-%m-%dT%H:%M:%S")
        if paid_at <= moment:
            total += float(row["amount"])
    return total
