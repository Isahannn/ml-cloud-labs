import pytest
from moto import mock_aws


@pytest.fixture
def aws_env(monkeypatch):
    monkeypatch.setenv("S3_ACCESS_KEY", "testing")
    monkeypatch.setenv("S3_SECRET_KEY", "testing")
    monkeypatch.setenv("S3_REGION", "us-east-1")
    monkeypatch.setenv("S3_BUCKET", "ml-lab")
    monkeypatch.delenv("S3_ENDPOINT", raising=False)


@mock_aws
def test_day_prefix_keeps_raw(aws_env, tmp_path):
    from s3util import (
        delete_prefix,
        ensure_bucket,
        object_exists,
        s3_client,
        upload_file,
    )

    raw = tmp_path / "shifts.csv"
    raw.write_text("courier_id,shift_date\nc000001,2026-10-02\n")
    stg = tmp_path / "shifts.parquet"
    stg.write_bytes(b"PAR1")

    ensure_bucket("ml-lab")
    upload_file(str(raw), "ml-lab", "raw/shifts/dt=2026-10-02/part-0001.csv")
    upload_file(str(stg), "ml-lab", "staging/shifts/dt=2026-10-02/part-0001.parquet")
    s3_client().put_object(
        Bucket="ml-lab",
        Key="staging/shifts/dt=2026-10-02/_SUCCESS",
        Body=b"ok\n",
    )
    assert object_exists("ml-lab", "raw/shifts/dt=2026-10-02/part-0001.csv")
    assert object_exists("ml-lab", "staging/shifts/dt=2026-10-02/_SUCCESS")

    delete_prefix("ml-lab", "staging/shifts/dt=2026-10-02/")
    assert not object_exists("ml-lab", "staging/shifts/dt=2026-10-02/_SUCCESS")
    assert object_exists("ml-lab", "raw/shifts/dt=2026-10-02/part-0001.csv")
