from pathlib import Path

from feature import order_sum
from publish import publish_day
from staging import read_raw
from store import connect, put_online


def sense_raw(ds: str, raw_path: Path) -> str:
    """Проверка входа. Нет файла — ошибка, не пустой день. Вернуть ds."""
    if not Path(raw_path).is_file():
        raise FileNotFoundError(f"нет сырья за {ds}: {raw_path}")
    return ds


def to_staging(ds: str, raw_path: Path, root: Path) -> str:
    """Записать день через publish_day. Вернуть ds."""
    publish_day(ds, raw_path, root)
    return ds


def to_online(ds: str, raw_path: Path, root: Path, client_id: str):
    """Посчитать order_sum на 12:00 и положить его в онлайн-полку. Вернуть это число."""
    value = order_sum(read_raw(raw_path), client_id, f"{ds}T12:00:00")
    conn = connect(Path(root) / "online.sqlite")
    try:
        put_online(conn, client_id, value)
    finally:
        conn.close()
    return value


def run_day(ds: str, raw_path: Path, root: Path, client_id: str):
    """Порядок графа: проверка, staging, онлайн. Эту функцию не меняют."""
    sense_raw(ds, raw_path)
    to_staging(ds, raw_path, root)
    return to_online(ds, raw_path, root, client_id)
