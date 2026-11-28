import hashlib
import os
from pathlib import Path

from s3util import (
    delete_prefix,
    download_file,
    ensure_bucket,
    object_exists,
    s3_client,
    upload_file,
)

DAY_A = "2026-10-02"
DAY_B = "2026-10-03"


def raw_key(day: str) -> str:
    return f"raw/shifts/dt={day}/part-0001.csv"


def staging_key(day: str) -> str:
    return f"staging/shifts/dt={day}/part-0001.parquet"


def staging_meta_key(day: str) -> str:
    return f"staging/shifts/dt={day}/metadata.json"


def staging_ok_key(day: str) -> str:
    return f"staging/shifts/dt={day}/_SUCCESS"


def features_key(day: str) -> str:
    # Вариант 2: витрина по зонам.
    name = "by-zone.parquet"
    return f"features/shifts/dt={day}/{name}"


def features_meta_key(day: str) -> str:
    return f"features/shifts/dt={day}/metadata.json"


def features_ok_key(day: str) -> str:
    return f"features/shifts/dt={day}/_SUCCESS"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def publish_day(day: str, csv_path: Path, parquet_path: Path, meta_path: Path) -> bool:
    """Кладёт raw и staging одного дня. Чужой день не трогает."""
    bucket = os.environ["S3_BUCKET"]
    ensure_bucket(bucket)
    delete_prefix(bucket, f"raw/shifts/dt={day}/")
    delete_prefix(bucket, f"staging/shifts/dt={day}/")

    upload_file(str(csv_path), bucket, raw_key(day))
    upload_file(str(parquet_path), bucket, staging_key(day))
    upload_file(str(meta_path), bucket, staging_meta_key(day))
    s3_client().put_object(Bucket=bucket, Key=staging_ok_key(day), Body=b"ok\n")

    dest = Path("data/local") / day
    raw_copy = dest / "raw.csv"
    stg_copy = dest / "stg.parquet"
    download_file(bucket, raw_key(day), str(raw_copy))
    download_file(bucket, staging_key(day), str(stg_copy))

    raw_ok = sha256(csv_path) == sha256(raw_copy)
    stg_ok = sha256(parquet_path) == sha256(stg_copy)
    print(f"day={day} bucket={bucket}")
    print(f"raw_key={raw_key(day)} sha256={sha256(csv_path)} bytes={csv_path.stat().st_size}")
    print(
        f"stg_key={staging_key(day)} sha256={sha256(parquet_path)} bytes={parquet_path.stat().st_size}"
    )
    print(f"success={object_exists(bucket, staging_ok_key(day))}")
    print("LAYERS_OK" if raw_ok and stg_ok else "LAYERS_MISMATCH")
    return raw_ok and stg_ok


def publish_features(day: str, parquet_path: Path, meta_path: Path) -> bool:
    """Самостоятельная часть.

    Сделайте по образцу publish_day, но только префикс features/shifts/dt={day}/.
    Ключи: features_key, features_meta_key, features_ok_key.
    _SUCCESS пишите последним. Чужой день не удаляйте.
    Скачайте копию в data/local/{day}/features.parquet и сверьте sha256.
    На успех напечатайте FEATURES_OK, иначе FEATURES_MISMATCH.
    """
    bucket = os.environ["S3_BUCKET"]
    ensure_bucket(bucket)
    delete_prefix(bucket, f"features/shifts/dt={day}/")

    upload_file(str(parquet_path), bucket, features_key(day))
    upload_file(str(meta_path), bucket, features_meta_key(day))
    s3_client().put_object(Bucket=bucket, Key=features_ok_key(day), Body=b"ok\n")

    feat_copy = Path("data/local") / day / "features.parquet"
    download_file(bucket, features_key(day), str(feat_copy))

    feat_ok = sha256(parquet_path) == sha256(feat_copy)
    print(
        f"feat_key={features_key(day)} sha256={sha256(parquet_path)} bytes={parquet_path.stat().st_size}"
    )
    print(f"features_success={object_exists(bucket, features_ok_key(day))}")
    print("FEATURES_OK" if feat_ok else "FEATURES_MISMATCH")
    return feat_ok
