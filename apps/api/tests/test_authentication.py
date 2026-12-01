from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.auth import AuthenticationError, AuthenticationService, _digest, safe_return_to
from app.config import Settings
from app.db import Base
from app.models import AuthLoginTransaction, AuthSession, ExternalIdentity, User


class FakeOIDCClient:
    def __init__(self, claims: dict[str, object] | None = None) -> None:
        self.claims = claims or {
            "sub": "auth0|new-user",
            "email": "new@example.test",
            "email_verified": True,
            "name": "New User",
        }
        self.verifier: str | None = None

    def authorization_url(self, **_: object) -> str:
        return "https://identity.example/authorize"

    def exchange_code(self, *, code: str, verifier: str) -> dict[str, object]:
        self.verifier = verifier
        if code != "valid-code":
            raise AuthenticationError("invalid code")
        return {"id_token": "test-token"}

    def verify_id_token(self, *, token: str, nonce: str) -> dict[str, object]:
        assert token == "test-token"
        assert nonce
        return self.claims


def settings() -> Settings:
    return Settings(
        auth0_domain="tenant.example",
        auth0_audience="https://api.nirmaan.example",
        auth0_client_id="client-id",
        auth0_client_secret="client-secret",
        auth0_callback_url="http://localhost:8000/api/v1/auth/callback",
        app_base_url="http://localhost:3000",
    )


def session() -> Session:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    return Session(engine)


def test_login_generates_server_side_pkce_transaction_and_rejects_open_redirect() -> None:
    db = session()
    service = AuthenticationService(settings(), FakeOIDCClient())
    url, state = service.begin_login(db, return_to="https://attacker.example", signup=False)
    transaction = db.scalar(select(AuthLoginTransaction))

    assert url == "https://identity.example/authorize"
    assert transaction is not None
    assert transaction.state_hash == _digest(state)
    assert transaction.state_hash != state
    assert transaction.code_verifier
    assert transaction.return_to == "/app"
    assert safe_return_to("//attacker.example", settings()) == "/app"
    db.close()


def test_missing_auth_configuration_fails_closed_without_exposing_values() -> None:
    db = session()
    service = AuthenticationService(
        Settings(_env_file=None, auth0_client_secret="sensitive-value"), FakeOIDCClient()
    )
    with pytest.raises(RuntimeError, match="not configured") as error:
        service.begin_login(db, return_to="/app", signup=False)
    assert "sensitive-value" not in str(error.value)
    db.close()


def test_callback_creates_identity_and_hashed_opaque_session_without_membership() -> None:
    db = session()
    oidc = FakeOIDCClient()
    service = AuthenticationService(settings(), oidc)
    _, state = service.begin_login(db, return_to="/app", signup=False)
    auth_session, raw_session, csrf_token, return_to = service.complete_login(
        db, state=state, transaction_cookie=state, code="valid-code"
    )

    assert return_to == "/app"
    assert auth_session.token_hash == _digest(raw_session)
    assert raw_session not in auth_session.token_hash
    assert auth_session.device_metadata == {"csrf_hash": _digest(csrf_token)}
    assert db.scalar(select(ExternalIdentity)).provider == "https://tenant.example/"
    assert db.scalar(select(User)).status == "active"
    assert oidc.verifier
    db.close()


def test_state_is_single_use_and_email_collision_never_links_an_account() -> None:
    db = session()
    existing = User(email="new@example.test", display_name="Existing")
    db.add(existing)
    db.flush()
    service = AuthenticationService(settings(), FakeOIDCClient())
    _, state = service.begin_login(db, return_to="/app", signup=False)

    with pytest.raises(AuthenticationError, match="already associated"):
        service.complete_login(db, state=state, transaction_cookie=state, code="valid-code")
    with pytest.raises(AuthenticationError, match="invalid or expired"):
        service.complete_login(db, state=state, transaction_cookie=state, code="valid-code")
    assert db.scalar(select(ExternalIdentity)) is None
    db.close()


def test_expired_session_and_csrf_origin_are_rejected() -> None:
    db = session()
    user = User(email="active@example.test", display_name="Active")
    db.add(user)
    db.flush()
    expired = AuthSession(
        user_id=user.id,
        token_hash=_digest("expired"),
        expires_at=datetime.now(UTC) - timedelta(minutes=1),
    )
    db.add(expired)
    db.flush()
    service = AuthenticationService(settings(), FakeOIDCClient())
    with pytest.raises(HTTPException) as error:
        service.get_context(db, "expired", None)
    assert error.value.status_code == 401

    active = AuthSession(
        user_id=user.id,
        token_hash=_digest("valid"),
        expires_at=datetime.now(UTC) + timedelta(minutes=1),
        device_metadata={"csrf_hash": _digest("csrf")},
    )
    db.add(active)
    db.flush()
    context = service.get_context(db, "valid", None)
    request = Request(
        {
            "type": "http",
            "headers": [(b"origin", b"https://attacker.example"), (b"x-csrf-token", b"csrf")],
        }
    )
    with pytest.raises(HTTPException) as csrf_error:
        service.validate_csrf(request, context)
    assert csrf_error.value.status_code == 403
    db.close()
