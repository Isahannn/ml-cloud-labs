"""15 вариантов лабораторной. Правила окна у всех одни.

Меняются дата, клиенты, суммы и коды городов.
grade_key нужен тестам и преподавателю. В решение его не копируют.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

WINDOW = timedelta(hours=6)
DELIVERED = "delivered"


def _clock(ds: str, hour: int, minute: int) -> datetime:
    year, month, day = (int(part) for part in ds.split("-"))
    return datetime(year, month, day, hour, minute)


def get_variant(n: int) -> dict:
    if n < 1 or n > 15:
        raise ValueError("номер варианта от 1 до 15")
    if n == 1:
        ds = "2026-08-15"
        primary, edge, quiet, missing = "c100", "c200", "c300", "c999"
        amounts = (999, 20, 30, 100, 50, 7, 10, 80, 5)
        cities = ("000210", "000015", "000007")
    else:
        ds = f"2026-09-{n:02d}"
        primary, edge, quiet, missing = (
            f"c{100 + 10 * n}",
            f"c{200 + 10 * n}",
            f"c{300 + 10 * n}",
            f"c{900 + n}",
        )
        amounts = (
            100 + 7 * n,
            10 + n,
            15 + 2 * n,
            40 + 3 * n,
            20 + n,
            3 + n,
            8 + n,
            50 + n,
            4 + n,
        )
        cities = (f"{200 + n:06d}", f"{10 + n:06d}", f"{n:06d}")
    left, morning, mid, hold, noon, late, edge_ok, edge_bad, quiet_amount = amounts
    return {
        "id": n,
        "ds": ds,
        "primary": primary,
        "edge": edge,
        "quiet": quiet,
        "missing": missing,
        "city_primary": cities[0],
        "city_edge": cities[1],
        "city_quiet": cities[2],
        "left": left,
        "morning": morning,
        "mid": mid,
        "hold": hold,
        "noon": noon,
        "late": late,
        "edge_ok": edge_ok,
        "edge_bad": edge_bad,
        "quiet_amount": quiet_amount,
    }


def rows_for(variant: dict) -> list:
    ds = variant["ds"]
    primary = variant["primary"]
    edge = variant["edge"]
    quiet = variant["quiet"]
    return [
        _row(primary, ds, 5, 30, variant["left"], DELIVERED, variant["city_primary"]),
        _row(primary, ds, 9, 0, variant["morning"], DELIVERED, variant["city_primary"]),
        _row(primary, ds, 10, 30, variant["mid"], DELIVERED, variant["city_primary"]),
        _row(primary, ds, 11, 0, variant["hold"], "hold", variant["city_primary"]),
        _row(primary, ds, 12, 0, variant["noon"], DELIVERED, variant["city_primary"]),
        _row(primary, ds, 15, 0, variant["late"], DELIVERED, variant["city_primary"]),
        _row(edge, ds, 8, 0, variant["edge_ok"], DELIVERED, variant["city_edge"]),
        _row(edge, ds, 14, 0, variant["edge_bad"], "cancelled", variant["city_edge"]),
        _row(quiet, ds, 8, 0, variant["quiet_amount"], DELIVERED, variant["city_quiet"]),
    ]


def _row(client_id, ds, hour, minute, amount, status, city_code) -> dict:
    return {
        "client_id": client_id,
        "event_time": _clock(ds, hour, minute),
        "amount": float(amount),
        "status": status,
        "city_code": city_code,
    }


def grade_key(variant: dict, client_id: str, as_of: str):
    """None, если клиента нет в ленте. Иначе сумма delivered в (as_of − 6ч; as_of]."""
    rows = rows_for(variant)
    if not any(row["client_id"] == str(client_id) for row in rows):
        return None
    moment = datetime.strptime(as_of, "%Y-%m-%dT%H:%M:%S")
    start = moment - WINDOW
    total = 0.0
    for row in rows:
        if row["client_id"] != str(client_id) or row["status"] != DELIVERED:
            continue
        if start < row["event_time"] <= moment:
            total += row["amount"]
    return total


def at(variant: dict, hour: int, minute: int) -> str:
    return f"{variant['ds']}T{hour:02d}:{minute:02d}:00"


def checkpoints(variant: dict) -> list:
    """Числа, которые печатает check.py."""
    return [
        (variant["primary"], at(variant, 11, 30), grade_key(variant, variant["primary"], at(variant, 11, 30))),
        (variant["primary"], at(variant, 12, 0), grade_key(variant, variant["primary"], at(variant, 12, 0))),
        (variant["primary"], at(variant, 5, 30), grade_key(variant, variant["primary"], at(variant, 5, 30))),
        (variant["edge"], at(variant, 12, 0), grade_key(variant, variant["edge"], at(variant, 12, 0))),
        (variant["quiet"], at(variant, 16, 0), grade_key(variant, variant["quiet"], at(variant, 16, 0))),
        (variant["quiet"], at(variant, 8, 0), grade_key(variant, variant["quiet"], at(variant, 8, 0))),
        (variant["missing"], at(variant, 12, 0), None),
    ]


def hidden_checkpoints(variant: dict) -> list:
    return [
        (variant["primary"], at(variant, 10, 30), grade_key(variant, variant["primary"], at(variant, 10, 30))),
        (variant["primary"], at(variant, 15, 0), grade_key(variant, variant["primary"], at(variant, 15, 0))),
        (variant["edge"], at(variant, 7, 0), grade_key(variant, variant["edge"], at(variant, 7, 0))),
        (variant["edge"], at(variant, 14, 0), grade_key(variant, variant["edge"], at(variant, 14, 0))),
    ]


def write_orders(variant: dict, path: Path) -> None:
    lines = ["order_id,client_id,event_time,amount,status,city_code"]
    for order_id, row in enumerate(rows_for(variant), start=1):
        moment = row["event_time"].strftime("%Y-%m-%dT%H:%M:%S")
        amount = int(row["amount"])
        lines.append(
            f"{order_id},{row['client_id']},{moment},{amount},{row['status']},{row['city_code']}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
