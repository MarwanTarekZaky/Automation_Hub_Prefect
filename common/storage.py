
import os
import boto3
from botocore.config import Config
from common.config import settings

_s3 = boto3.client(
    's3',
    endpoint_url=settings.S3_ENDPOINT,
    aws_access_key_id=settings.S3_ACCESS_KEY,
    aws_secret_access_key=settings.S3_SECRET_KEY,
    region_name=settings.S3_REGION,
    config=Config(signature_version='s3v4')
)

def upload_bytes(key: str, data: bytes, content_type: str = 'application/octet-stream'):
    _s3.put_object(Bucket=settings.S3_BUCKET, Key=key, Body=data, ContentType=content_type)


def list_objects(prefix: str = ''):
    resp = _s3.list_objects_v2(Bucket=settings.S3_BUCKET, Prefix=prefix)
    return [o['Key'] for o in resp.get('Contents', [])]


def download_object(key: str, dest_path: str):
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    _s3.download_file(settings.S3_BUCKET, key, dest_path)
