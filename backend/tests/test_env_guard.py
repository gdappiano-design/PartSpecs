"""Unit tests for symmetric DEV/PROD environment isolation guards."""

import pytest

from app.core.config import Settings

_ENV_PREFIXES = ("APP_", "POSTGRES_", "DATABASE_URL", "REDIS_URL", "MINIO_", "M3_")


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Isolate tests from host/CI environment variables."""
    import os

    for key in list(os.environ):
        if key.startswith(_ENV_PREFIXES):
            monkeypatch.delenv(key, raising=False)


def _valid_prod_kwargs() -> dict[str, object]:
    return {
        "app_env": "prod",
        "app_debug": False,
        "postgres_db": "partspecs_prod",
        "database_url": "postgresql+asyncpg://partspecs:Str0ngPr0dP4ss@localhost:5433/partspecs_prod",
        "redis_url": "redis://localhost:6380/0",
        "minio_bucket": "partspecs-prod",
        "m3_env": "prod",
    }


def test_dev_defaults_are_valid() -> None:
    cfg = Settings()
    assert cfg.app_env == "dev"
    assert cfg.m3_env == "test"


def test_prod_valid_configuration_passes() -> None:
    cfg = Settings(**_valid_prod_kwargs())
    assert cfg.app_env == "prod"
    assert cfg.m3_env == "prod"


def test_dev_cannot_target_m3_prod() -> None:
    with pytest.raises(ValueError, match="M3_ENV=prod"):
        Settings(app_env="dev", m3_env="prod")


def test_dev_cannot_target_prod_database_name_or_url() -> None:
    with pytest.raises(ValueError, match="PROD database"):
        Settings(app_env="dev", postgres_db="partspecs_prod")
    with pytest.raises(ValueError, match="PROD database"):
        Settings(
            app_env="dev",
            database_url="postgresql+asyncpg://partspecs:ok@localhost:5433/partspecs_dev",
        )


def test_dev_cannot_target_prod_redis_or_bucket() -> None:
    with pytest.raises(ValueError, match="PROD Redis"):
        Settings(app_env="dev", redis_url="redis://localhost:6380/0")
    with pytest.raises(ValueError, match="PROD MinIO bucket"):
        Settings(app_env="dev", minio_bucket="partspecs-prod")


def test_prod_forbids_debug_and_dev_targets() -> None:
    with pytest.raises(ValueError, match="APP_DEBUG"):
        Settings(**{**_valid_prod_kwargs(), "app_debug": True})
    with pytest.raises(ValueError, match="M3_ENV=prod"):
        Settings(**{**_valid_prod_kwargs(), "m3_env": "test"})
    with pytest.raises(ValueError, match="DEV database"):
        Settings(**{**_valid_prod_kwargs(), "postgres_db": "partspecs_dev"})
    with pytest.raises(ValueError, match="DEV Redis"):
        Settings(**{**_valid_prod_kwargs(), "redis_url": "redis://localhost:6379/0"})
    with pytest.raises(ValueError, match="DEV MinIO bucket"):
        Settings(**{**_valid_prod_kwargs(), "minio_bucket": "partspecs-dev"})
    with pytest.raises(ValueError, match="placeholder"):
        Settings(
            **{
                **_valid_prod_kwargs(),
                "database_url": "postgresql+asyncpg://partspecs:changeme@localhost:5433/partspecs_prod",
            }
        )
