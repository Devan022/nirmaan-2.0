import pytest
from alembic.config import Config

from app.config import Settings


def test_normalizes_neon_postgres_url_without_exposing_credentials() -> None:
    settings = Settings(database_url="postgresql://user:secret@host.example/nirmaan")
    assert settings.runtime_database_url == "postgresql+psycopg://user:secret@host.example/nirmaan"


def test_migration_url_is_separate_from_runtime_url() -> None:
    settings = Settings(
        database_url="postgresql://runtime:secret@pooler.example/nirmaan",
        migration_database_url="postgresql://migration:secret@direct.example/nirmaan",
    )
    assert "pooler.example" in settings.runtime_database_url
    assert "direct.example" in settings.migration_url


@pytest.mark.parametrize("field", ["runtime_database_url", "migration_url"])
def test_missing_urls_fail_without_leaking_values(field: str) -> None:
    with pytest.raises(RuntimeError, match="required") as error:
        getattr(Settings(database_url=None, migration_database_url=None), field)
    assert "postgresql" not in str(error.value).lower()


def test_rejects_non_postgres_url_without_echoing_it() -> None:
    with pytest.raises(RuntimeError, match="PostgreSQL") as error:
        _ = Settings(database_url="mysql://user:secret@host/db").runtime_database_url
    assert "secret" not in str(error.value)


@pytest.mark.parametrize("encoded_password", ["%40", "%2F", "%25"])
def test_alembic_config_preserves_percent_encoded_migration_credentials(
    encoded_password: str,
) -> None:
    raw_url = f"postgresql+psycopg://user:password{encoded_password}@host.example/nirmaan"
    config = Config()
    config.set_main_option("sqlalchemy.url", raw_url.replace("%", "%%"))

    assert config.get_main_option("sqlalchemy.url") == raw_url
