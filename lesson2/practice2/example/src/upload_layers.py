import hashlib
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from s3util import (
    delete_prefix,
    download_file,
    ensure_bucket,
    object_exists,
    s3_client,
    upload_file,
)

BUCKET = os.environ["S3_BUCKET"]
RAW_KEY = "raw/tickets/dt=2026-09-01/part-0001.csv"
STG_KEY = "staging/tickets/dt=2026-09-01/part-0001.parquet"
META_KEY = "staging/tickets/dt=2026-09-01/metadata.json"
OK_KEY = "staging/tickets/dt=2026-09-01/_SUCCESS"

RAW_SRC = Path("data/tickets.csv")
STG_SRC = Path("data/tickets.parquet")
META_SRC = Path("data/metadata.json")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ensure_bucket(BUCKET)
    delete_prefix(BUCKET, "raw/tickets/dt=2026-09-01/")
    delete_prefix(BUCKET, "staging/tickets/dt=2026-09-01/")

    upload_file(str(RAW_SRC), BUCKET, RAW_KEY)
    upload_file(str(STG_SRC), BUCKET, STG_KEY)
    upload_file(str(META_SRC), BUCKET, META_KEY)
    s3_client().put_object(Bucket=BUCKET, Key=OK_KEY, Body=b"ok\n")

    raw_copy = Path("data/local/raw.csv")
    stg_copy = Path("data/local/stg.parquet")
    download_file(BUCKET, RAW_KEY, str(raw_copy))
    download_file(BUCKET, STG_KEY, str(stg_copy))

    raw_ok = sha256(RAW_SRC) == sha256(raw_copy)
    stg_ok = sha256(STG_SRC) == sha256(stg_copy)
    print(f"bucket={BUCKET}")
    print(f"raw_key={RAW_KEY} sha256={sha256(RAW_SRC)} bytes={RAW_SRC.stat().st_size}")
    print(f"stg_key={STG_KEY} sha256={sha256(STG_SRC)} bytes={STG_SRC.stat().st_size}")
    print(f"success={object_exists(BUCKET, OK_KEY)}")
    print("LAYERS_OK" if raw_ok and stg_ok else "LAYERS_MISMATCH")


if __name__ == "__main__":
    main()
