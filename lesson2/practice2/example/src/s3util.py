import os
from pathlib import Path

import boto3
from botocore.client import Config


def s3_client():
    kwargs = {
        "aws_access_key_id": os.environ["S3_ACCESS_KEY"],
        "aws_secret_access_key": os.environ["S3_SECRET_KEY"],
        "region_name": os.environ.get("S3_REGION", "us-east-1"),
        "config": Config(signature_version="s3v4"),
    }
    endpoint = os.environ.get("S3_ENDPOINT")
    if endpoint:
        kwargs["endpoint_url"] = endpoint
    return boto3.client("s3", **kwargs)


def ensure_bucket(bucket: str) -> None:
    client = s3_client()
    existing = {b["Name"] for b in client.list_buckets().get("Buckets", [])}
    if bucket not in existing:
        client.create_bucket(Bucket=bucket)


def upload_file(local_path: str, bucket: str, key: str) -> None:
    s3_client().upload_file(local_path, bucket, key)


def download_file(bucket: str, key: str, local_path: str) -> None:
    Path(local_path).parent.mkdir(parents=True, exist_ok=True)
    s3_client().download_file(bucket, key, local_path)


def object_exists(bucket: str, key: str) -> bool:
    resp = s3_client().list_objects_v2(Bucket=bucket, Prefix=key)
    keys = [item["Key"] for item in resp.get("Contents") or []]
    return key in keys


def delete_prefix(bucket: str, prefix: str) -> None:
    client = s3_client()
    token = None
    while True:
        kwargs = {"Bucket": bucket, "Prefix": prefix}
        if token:
            kwargs["ContinuationToken"] = token
        resp = client.list_objects_v2(**kwargs)
        keys = [{"Key": item["Key"]} for item in resp.get("Contents") or []]
        if keys:
            client.delete_objects(Bucket=bucket, Delete={"Objects": keys})
        token = resp.get("NextContinuationToken")
        if not token:
            break
