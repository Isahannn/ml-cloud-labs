"""Самостоятельная часть. Второй день и витрина, не стирая день 2026-10-02."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
if not load_dotenv(ROOT / ".env"):
    raise SystemExit("Нет файла lab/.env. Выполните: cp .env.example .env")

from features import build_summary
from publish import (
    DAY_A,
    DAY_B,
    features_ok_key,
    publish_day,
    publish_features,
    raw_key,
    staging_ok_key,
)
from s3util import object_exists, s3_client


def count_parts(bucket: str, prefix: str) -> int:
    paginator = s3_client().get_paginator("list_objects_v2")
    return sum(
        1
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix)
        for item in page.get("Contents") or []
        if item["Key"].rsplit("/", 1)[-1].startswith("part-0001")
    )


def main() -> None:
    bucket = os.environ["S3_BUCKET"]

    build_summary(
        Path("data/shifts.parquet"),
        Path("data/features-day1.parquet"),
        Path("data/features-day1.json"),
        DAY_A,
    )
    build_summary(
        Path("data/shifts-day2.parquet"),
        Path("data/features-day2.parquet"),
        Path("data/features-day2.json"),
        DAY_B,
    )

    print(f"--- 1. features {DAY_A}")
    feat_a = publish_features(
        DAY_A, Path("data/features-day1.parquet"), Path("data/features-day1.json")
    )
    print(f"--- 2. raw + staging {DAY_B}")
    layers_b = publish_day(
        DAY_B,
        Path("data/shifts-day2.csv"),
        Path("data/shifts-day2.parquet"),
        Path("data/metadata-day2.json"),
    )
    print(f"--- 3. features {DAY_B}")
    feat_b = publish_features(
        DAY_B, Path("data/features-day2.parquet"), Path("data/features-day2.json")
    )

    print(f"--- 4. день {DAY_A} на месте?")
    checks = {
        raw_key(DAY_A): object_exists(bucket, raw_key(DAY_A)),
        staging_ok_key(DAY_A): object_exists(bucket, staging_ok_key(DAY_A)),
        features_ok_key(DAY_A): object_exists(bucket, features_ok_key(DAY_A)),
    }
    for key, ok in checks.items():
        print(f"{key} exists={ok}")
    day_a_alive = all(checks.values())
    print("DAY10_STILL_THERE" if day_a_alive else "DAY10_LOST")

    print(
        f"part-0001 count: raw={count_parts(bucket, 'raw/shifts/')} "
        f"staging={count_parts(bucket, 'staging/shifts/')}"
    )
    ok = layers_b and feat_a and feat_b and day_a_alive
    print("INDEPENDENT_OK" if ok else "INDEPENDENT_FAIL")


if __name__ == "__main__":
    main()
