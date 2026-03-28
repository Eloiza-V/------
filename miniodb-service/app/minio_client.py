import io
import json
import logging

from minio import Minio
from minio.error import S3Error

logger = logging.getLogger(__name__)

_client: Minio | None = None
_bucket: str | None = None
_public_url: str | None = None


def init_minio(app) -> None:
    global _client, _bucket, _public_url
    try:
        _client = Minio(
            endpoint=app.config["MINIO_ENDPOINT"],
            access_key=app.config["MINIO_ACCESS_KEY"],
            secret_key=app.config["MINIO_SECRET_KEY"],
            secure=app.config["MINIO_SECURE"],
        )
        _bucket = app.config["MINIO_BUCKET"]
        _public_url = app.config["MINIO_PUBLIC_URL"].rstrip("/")
        _ensure_bucket()
        logger.info("[minio_client] Ready. bucket=%s public_url=%s", _bucket, _public_url)
    except Exception as e:
        logger.error("[minio_client] Initialization failed: %s", e)


def _ensure_bucket() -> None:
    try:
        if not _client.bucket_exists(_bucket):
            _client.make_bucket(_bucket)
            logger.info("[minio_client] Bucket '%s' created.", _bucket)
        else:
            logger.info("[minio_client] Bucket '%s' already exists.", _bucket)
        _set_public_policy()
    except Exception as e:
        logger.error("[minio_client] Bucket init error: %s", e)


def _set_public_policy() -> None:
    policy = json.dumps({
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"AWS": ["*"]},
                "Action": ["s3:GetObject"],
                "Resource": [f"arn:aws:s3:::{_bucket}/*"],
            }
        ],
    })
    try:
        _client.set_bucket_policy(_bucket, policy)
        logger.info("[minio_client] Public read policy set on bucket '%s'.", _bucket)
    except Exception as e:
        logger.error("[minio_client] Failed to set bucket policy: %s", e)


def upload_file(data: bytes, object_name: str, content_type: str) -> str:
    """Upload bytes to MinIO. Returns object_name on success."""
    _client.put_object(
        bucket_name=_bucket,
        object_name=object_name,
        data=io.BytesIO(data),
        length=len(data),
        content_type=content_type,
    )
    return object_name


def get_public_url(object_name: str) -> str:
    """Return a permanent public URL for the object."""
    return f"{_public_url}/{_bucket}/{object_name}"


def delete_object(object_name: str) -> None:
    """Remove an object from the bucket."""
    _client.remove_object(bucket_name=_bucket, object_name=object_name)
