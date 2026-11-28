import sqlite3
from pathlib import Path


def connect(path: Path) -> sqlite3.Connection:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS online_feature ("
        "client_id TEXT PRIMARY KEY, value REAL)"
    )
    return conn


def put_online(conn: sqlite3.Connection, client_id: str, value: float) -> None:
    """Поставить value для client_id.

    Повторный вызов заменяет прежнее число. Прибавлять его нельзя:
    два вызова с 50 оставляют 50, а не 100.
    """
    conn.execute(
        "INSERT INTO online_feature (client_id, value) VALUES (?, ?) "
        "ON CONFLICT(client_id) DO UPDATE SET value = excluded.value",
        (str(client_id), value),
    )
    conn.commit()


def get_online(conn: sqlite3.Connection, client_id: str):
    """Вернуть последнее value или None, если client_id в таблице нет."""
    row = conn.execute(
        "SELECT value FROM online_feature WHERE client_id = ?", (str(client_id),)
    ).fetchone()
    return None if row is None else row[0]
