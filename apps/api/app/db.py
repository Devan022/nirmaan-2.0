from __future__ import annotations

from functools import lru_cache

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.config import get_settings


class Base(DeclarativeBase):
    """Base class for future SQLAlchemy models."""


@lru_cache
def get_engine() -> Engine:
    """Return the process-wide pooled database engine when persistence is configured."""
    settings = get_settings()
    engine_options: dict[object, object] = {
        "pool_pre_ping": True,
        "connect_args": {"connect_timeout": settings.database_connect_timeout_seconds},
    }
    # Vercel instances are short lived; Neon pooled endpoints provide the shared pool.
    if settings.app_env.lower() == "production":
        engine_options["poolclass"] = NullPool
    else:
        engine_options.update(
            pool_size=settings.database_pool_size,
            max_overflow=settings.database_max_overflow,
            pool_timeout=settings.database_pool_timeout_seconds,
            pool_recycle=settings.database_pool_recycle_seconds,
        )
    return create_engine(
        settings.runtime_database_url,
        **engine_options,
    )


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_db_session() -> Session:
    """FastAPI dependency: commit only at the command boundary, rollback on failure."""
    session = get_session_factory()()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def database_is_ready() -> bool:
    """Check connectivity without exposing connection failures to callers."""
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        return False
    return True


def dispose_engine() -> None:
    """Release pooled connections during orderly process shutdown."""
    if get_engine.cache_info().currsize:
        get_engine().dispose()
        get_engine.cache_clear()
        get_session_factory.cache_clear()
