import sqlite3
from pathlib import Path


def connect(path: Path) -> sqlite3.Connection:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS online_feature ("
        "user_id TEXT PRIMARY KEY, value REAL)"
    )
    return conn


def put_online(conn: sqlite3.Connection, user_id: str, value: float) -> None:
    conn.execute("DELETE FROM online_feature WHERE user_id = ?", (str(user_id),))
    conn.execute(
        "INSERT INTO online_feature(user_id, value) VALUES (?, ?)",
        (str(user_id), float(value)),
    )
    conn.commit()


def get_online(conn: sqlite3.Connection, user_id: str):
    row = conn.execute(
        "SELECT value FROM online_feature WHERE user_id = ?",
        (str(user_id),),
    ).fetchone()
    if row is None:
        return None
    return row[0]
