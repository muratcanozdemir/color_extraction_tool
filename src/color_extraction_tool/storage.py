"""Images and results in S3-compatible object storage.

Objects are named after the SHA-256 of the image, so the bucket doubles as the
cache: `images/<id>` holds an upload and `results/<id>-<n>.json` its palette.
"""

import io
import json
from functools import cache

from minio import Minio
from minio.error import S3Error

from .settings import Settings


class Storage:
    """A thin wrapper around one S3 bucket."""

    def __init__(self, client: Minio, bucket: str):
        self.client = client
        self.bucket = bucket

    def ensure_bucket(self) -> None:
        """Create the bucket if it does not exist."""
        if self.client.bucket_exists(self.bucket):
            return
        try:
            self.client.make_bucket(self.bucket)
        except S3Error as error:
            if error.code != "BucketAlreadyOwnedByYou":  # another process won the race
                raise

    def get(self, key: str) -> tuple[bytes, str] | None:
        """Return an object's bytes and content type, or `None` if it does not exist."""
        try:
            response = self.client.get_object(self.bucket, key)
        except S3Error as error:
            if error.code in ("NoSuchKey", "NoSuchBucket"):
                return None
            raise
        try:
            return response.read(), response.headers["content-type"]
        finally:
            response.close()
            response.release_conn()

    def put(self, key: str, data: bytes, content_type: str) -> None:
        """Store an object."""
        self.client.put_object(
            self.bucket, key, io.BytesIO(data), len(data), content_type=content_type
        )

    def get_result(self, image_id: str, n_colors: int) -> dict | None:
        """Return a stored result, or `None` if there is none yet."""
        found = self.get(result_key(image_id, n_colors))
        return json.loads(found[0]) if found else None

    def put_result(self, image_id: str, n_colors: int, result: dict) -> None:
        """Store a result."""
        data = json.dumps(result).encode()
        self.put(result_key(image_id, n_colors), data, "application/json")


def image_key(image_id: str) -> str:
    """Object name of an uploaded image."""
    return f"images/{image_id}"


def result_key(image_id: str, n_colors: int) -> str:
    """Object name of the result for an image and color count."""
    return f"results/{image_id}-{n_colors}.json"


@cache
def get_storage() -> Storage:
    """The storage configured by the environment, created on first use."""
    settings = Settings.from_env()
    client = Minio(
        settings.s3_endpoint,
        access_key=settings.s3_access_key,
        secret_key=settings.s3_secret_key,
        secure=settings.s3_secure,
    )
    storage = Storage(client, settings.s3_bucket)
    storage.ensure_bucket()
    return storage
