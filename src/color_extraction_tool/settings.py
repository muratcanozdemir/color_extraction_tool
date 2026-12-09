"""Server configuration, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Where the server finds S3 storage and Redis. See the configuration docs."""

    s3_endpoint: str = "localhost:9000"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin123"
    s3_bucket: str = "color-extraction"
    s3_secure: bool = False
    redis_url: str = "redis://localhost:6379/0"
    max_upload_bytes: int = 10 * 1024 * 1024

    @classmethod
    def from_env(cls) -> "Settings":
        """Build settings from the environment, using the defaults for unset variables."""
        env = os.environ
        return cls(
            s3_endpoint=env.get("S3_ENDPOINT", cls.s3_endpoint),
            s3_access_key=env.get("S3_ACCESS_KEY", cls.s3_access_key),
            s3_secret_key=env.get("S3_SECRET_KEY", cls.s3_secret_key),
            s3_bucket=env.get("S3_BUCKET", cls.s3_bucket),
            s3_secure=env.get("S3_SECURE", "").lower() in ("1", "true", "yes"),
            redis_url=env.get("REDIS_URL", cls.redis_url),
            max_upload_bytes=int(env.get("MAX_UPLOAD_BYTES", cls.max_upload_bytes)),
        )
