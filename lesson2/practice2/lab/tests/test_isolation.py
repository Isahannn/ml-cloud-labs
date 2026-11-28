import pytest
from moto import mock_aws

BUCKET = "ml-lab"


@pytest.fixture
def aws_env(monkeypatch):
    monkeypatch.setenv("S3_ACCESS_KEY", "testing")
    monkeypatch.setenv("S3_SECRET_KEY", "testing")
    monkeypatch.setenv("S3_REGION", "us-east-1")
    monkeypatch.setenv("S3_BUCKET", BUCKET)
    monkeypatch.delenv("S3_ENDPOINT", raising=False)


@mock_aws
def test_day11_features_do_not_erase_day10(aws_env):
    """Без Docker. Снимите S3_ENDPOINT.

    Положите крошечные объекты дня 2026-10-02 и дня 2026-10-03:
    raw part, staging _SUCCESS и features _SUCCESS каждого дня.
    Вызовите delete_prefix только для features/shifts/dt=2026-10-03/.
    День 03.10.2026: features _SUCCESS исчез.
    День 02.10.2026: raw и features _SUCCESS на месте.
    День 03.10.2026: raw на месте.
    """
    from s3util import delete_prefix, ensure_bucket, object_exists, s3_client

    keys = []
    for day in ("2026-10-02", "2026-10-03"):
        keys += [
            f"raw/shifts/dt={day}/part-0001.csv",
            f"staging/shifts/dt={day}/_SUCCESS",
            f"features/shifts/dt={day}/_SUCCESS",
        ]

    ensure_bucket(BUCKET)
    client = s3_client()
    for key in keys:
        client.put_object(Bucket=BUCKET, Key=key, Body=b"ok\n")
    for key in keys:
        assert object_exists(BUCKET, key)

    delete_prefix(BUCKET, "features/shifts/dt=2026-10-03/")

    assert not object_exists(BUCKET, "features/shifts/dt=2026-10-03/_SUCCESS")
    assert object_exists(BUCKET, "raw/shifts/dt=2026-10-02/part-0001.csv")
    assert object_exists(BUCKET, "features/shifts/dt=2026-10-02/_SUCCESS")
    assert object_exists(BUCKET, "raw/shifts/dt=2026-10-03/part-0001.csv")
