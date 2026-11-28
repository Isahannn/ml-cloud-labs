import pytest
from moto import mock_aws


@pytest.fixture
def aws_env(monkeypatch, tmp_path):
    monkeypatch.setenv("S3_ACCESS_KEY", "testing")
    monkeypatch.setenv("S3_SECRET_KEY", "testing")
    monkeypatch.setenv("S3_REGION", "us-east-1")
    monkeypatch.setenv("S3_BUCKET", "ml-lab")
    monkeypatch.delenv("S3_ENDPOINT", raising=False)
    return tmp_path


@mock_aws
def test_layers_and_success(aws_env):
    from s3util import (
        delete_prefix,
        ensure_bucket,
        object_exists,
        s3_client,
        upload_file,
    )

    raw = aws_env / "tickets.csv"
    raw.write_text("ticket_id,opened_on\nt000001,2026-09-01\n")
    stg = aws_env / "tickets.parquet"
    stg.write_bytes(b"PAR1")

    ensure_bucket("ml-lab")
    upload_file(str(raw), "ml-lab", "raw/tickets/dt=2026-09-01/part-0001.csv")
    upload_file(str(stg), "ml-lab", "staging/tickets/dt=2026-09-01/part-0001.parquet")
    s3_client().put_object(
        Bucket="ml-lab",
        Key="staging/tickets/dt=2026-09-01/_SUCCESS",
        Body=b"ok\n",
    )
    assert object_exists("ml-lab", "raw/tickets/dt=2026-09-01/part-0001.csv")
    assert object_exists("ml-lab", "staging/tickets/dt=2026-09-01/_SUCCESS")

    delete_prefix("ml-lab", "staging/tickets/dt=2026-09-01/")
    assert not object_exists("ml-lab", "staging/tickets/dt=2026-09-01/_SUCCESS")
    assert object_exists("ml-lab", "raw/tickets/dt=2026-09-01/part-0001.csv")
