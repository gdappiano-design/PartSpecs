"""Application settings with strict symmetric DEV/PROD separation guards."""

from typing import Literal
from urllib.parse import urlparse

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_PLACEHOLDER_MARKERS = ("changeme", "change_me")


class Settings(BaseSettings):
    """Typed environment settings loaded from .env.dev or .env.prod."""

    model_config = SettingsConfigDict(env_file_encoding="utf-8", extra="ignore")

    app_env: Literal["dev", "prod"] = "dev"
    app_debug: bool = False
    api_port: int = 8000

    postgres_db: str = "partspecs_dev"
    database_url: str = "postgresql+asyncpg://partspecs:changeme@localhost:5432/partspecs_dev"
    redis_url: str = "redis://localhost:6379/0"
    minio_bucket: str = "partspecs-dev"

    m3_env: Literal["test", "prod"] = "test"
    m3_sync_mode: Literal["CSV_EXPORT", "ION_API", "ION_BOD"] = "CSV_EXPORT"

    @model_validator(mode="after")
    def validate_env_isolation(self) -> "Settings":
        """Enforce symmetric isolation so DEV never hits PROD and PROD never hits DEV."""
        db_parsed = urlparse(self.database_url)
        db_name_from_url = db_parsed.path.lstrip("/").lower()
        db_port = db_parsed.port
        db_password = (db_parsed.password or "").lower()
        redis_port = urlparse(self.redis_url).port

        if self.app_env == "dev":
            if self.m3_env == "prod":
                raise ValueError("APP_ENV=dev cannot target M3_ENV=prod.")
            if "prod" in self.postgres_db.lower() or "prod" in db_name_from_url or db_port == 5433:
                raise ValueError("APP_ENV=dev cannot target a PROD database.")
            if redis_port == 6380:
                raise ValueError("APP_ENV=dev cannot target PROD Redis port 6380.")
            if "prod" in self.minio_bucket.lower():
                raise ValueError("APP_ENV=dev cannot target a PROD MinIO bucket.")

        if self.app_env == "prod":
            if self.app_debug:
                raise ValueError("APP_DEBUG must be false when APP_ENV=prod.")
            if self.m3_env != "prod":
                raise ValueError("APP_ENV=prod requires M3_ENV=prod.")
            if "dev" in self.postgres_db.lower() or "dev" in db_name_from_url or db_port == 5432:
                raise ValueError("APP_ENV=prod cannot target a DEV database or port 5432.")
            if redis_port == 6379:
                raise ValueError("APP_ENV=prod cannot target DEV Redis port 6379.")
            if "dev" in self.minio_bucket.lower():
                raise ValueError("APP_ENV=prod cannot target a DEV MinIO bucket.")
            if any(marker in db_password for marker in _PLACEHOLDER_MARKERS):
                raise ValueError("APP_ENV=prod cannot use placeholder database credentials.")

        return self
