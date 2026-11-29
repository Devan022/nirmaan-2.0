from __future__ import annotations

from functools import lru_cache
from urllib.parse import urlsplit, urlunsplit

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str | None = None
    migration_database_url: str | None = None
    log_level: str = "INFO"
    cors_origins: str = ""
    trusted_proxy_ips: str = ""
    database_pool_size: int = Field(default=5, ge=1, le=50)
    database_max_overflow: int = Field(default=5, ge=0, le=50)
    database_pool_timeout_seconds: int = Field(default=30, ge=1, le=120)
    database_pool_recycle_seconds: int = Field(default=1800, ge=60, le=86400)
    database_connect_timeout_seconds: int = Field(default=10, ge=1, le=60)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def trusted_proxy_ip_list(self) -> list[str]:
        return [address.strip() for address in self.trusted_proxy_ips.split(",") if address.strip()]

    def validate_runtime(self) -> None:
        if self.is_production and not self.database_url:
            raise RuntimeError("DATABASE_URL must be configured in production")
        if self.is_production and not self.cors_origin_list:
            raise RuntimeError("CORS_ORIGINS must be configured in production")

    @staticmethod
    def normalize_database_url(value: str, *, variable_name: str) -> str:
        """Accept Neon/Postgres URLs while requiring SQLAlchemy's psycopg driver."""
        try:
            parsed = urlsplit(value)
        except ValueError as error:
            raise RuntimeError(f"{variable_name} must be a valid PostgreSQL URL") from error
        scheme = parsed.scheme
        if scheme in {"postgres", "postgresql"}:
            scheme = "postgresql+psycopg"
        if scheme != "postgresql+psycopg" or not parsed.hostname:
            raise RuntimeError(f"{variable_name} must be a PostgreSQL connection URL")
        return urlunsplit((scheme, parsed.netloc, parsed.path, parsed.query, parsed.fragment))

    @property
    def runtime_database_url(self) -> str:
        if not self.database_url:
            raise RuntimeError("DATABASE_URL is required for database access")
        return self.normalize_database_url(self.database_url, variable_name="DATABASE_URL")

    @property
    def migration_url(self) -> str:
        if not self.migration_database_url:
            raise RuntimeError("MIGRATION_DATABASE_URL is required for Alembic migrations")
        return self.normalize_database_url(
            self.migration_database_url, variable_name="MIGRATION_DATABASE_URL"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
