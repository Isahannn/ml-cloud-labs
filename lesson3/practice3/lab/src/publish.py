import hashlib
import json
import shutil
from pathlib import Path

from staging import read_raw, write_staging


def publish_day(ds: str, raw_path: Path, root: Path) -> dict:
    """Записать день ds под root и вернуть словарь metadata.

    Ключи:
    - raw/orders/dt={ds}/part-0001.csv — копия байтов raw_path;
    - staging/orders/dt={ds}/part-0001.parquet — write_staging от read_raw;
    - staging/orders/dt={ds}/metadata.json;
    - staging/orders/dt={ds}/_SUCCESS — текст ok и перевод строки, писать последним.

    Повтор для того же ds сначала удаляет только эти две папки дня,
    затем пишет их заново. Соседние dt= не удалять.
    В metadata поля: layer=staging, dt, rows, sha256 parquet, compression=zstd,
    raw_step=elt, staging_step=etl.
    elt: сырой CSV кладётся как пришёл, сумму по нему можно посчитать уже в хранилище.
    etl: сумма и схема считаются в коде, и только потом пишется parquet.
    """
    root = Path(root)
    raw_dir = root / "raw" / "orders" / f"dt={ds}"
    stg_dir = root / "staging" / "orders" / f"dt={ds}"
    for day_dir in (raw_dir, stg_dir):
        if day_dir.exists():
            shutil.rmtree(day_dir)
    raw_dir.mkdir(parents=True)
    stg_dir.mkdir(parents=True)

    shutil.copyfile(raw_path, raw_dir / "part-0001.csv")

    frame = read_raw(raw_path)
    parquet = stg_dir / "part-0001.parquet"
    write_staging(frame, parquet)

    meta = {
        "layer": "staging",
        "dt": ds,
        "rows": int(len(frame)),
        "sha256": hashlib.sha256(parquet.read_bytes()).hexdigest(),
        "compression": "zstd",
        "raw_step": "elt",
        "staging_step": "etl",
    }
    (stg_dir / "metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (stg_dir / "_SUCCESS").write_text("ok\n", encoding="utf-8")
    return meta
