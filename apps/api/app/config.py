from __future__ import annotations

from functools import lru_cache
from urllib.parse import urlparse, urlsplit, urlunsplit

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
    auth0_domain: str | None = None
    auth0_audience: str | None = None
    auth0_client_id: str | None = None
    auth0_client_secret: str | None = None
    auth0_callback_url: str | None = None
    app_base_url: str | None = None
    auth_session_ttl_minutes: int = Field(default=480, ge=5, le=43200)
    auth_transaction_ttl_minutes: int = Field(default=10, ge=1, le=30)
    auth_session_cookie_name: str = "nirmaan_session"
    auth_csrf_cookie_name: str = "nirmaan_csrf"
    auth_transaction_cookie_name: str = "nirmaan_login_transaction"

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

    @property
    def auth_enabled(self) -> bool:
        return all(
            (
                self.auth0_domain,
                self.auth0_audience,
                self.auth0_client_id,
                self.auth0_client_secret,
                self.auth0_callback_url,
                self.app_base_url,
            )
        )

    @property
    def auth0_issuer(self) -> str:
        if not self.auth0_domain:
            raise RuntimeError("Authentication is not configured")
        return f"https://{self.auth0_domain.strip().removeprefix('https://').rstrip('/')}/"

    def validate_auth_configuration(self) -> None:
        if not self.auth_enabled:
            raise RuntimeError("Authentication is not configured")
        for value in (self.auth0_callback_url, self.app_base_url):
            parsed = urlparse(value or "")
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise RuntimeError("Authentication URL configuration is invalid")
        if self.is_production and (self.auth0_callback_url or "").startswith("http://"):
            raise RuntimeError("Authentication callback must use HTTPS in production")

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
