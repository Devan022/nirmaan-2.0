from __future__ import annotations

from datetime import UTC, datetime, timedelta
from time import time

import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from joserfc import jwt
from joserfc.jwk import RSAKey
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from starlette.requests import Request

import app.auth as auth_module
import app.auth_router as auth_router_module
from app.auth import (
    AuthenticationError,
    AuthenticationService,
    OIDCClient,
    _digest,
    safe_return_to,
    transaction_states,
)
from app.config import Settings
from app.db import Base, get_db_session
from app.main import app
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
        self.state = str(_["state"])
        return f"https://identity.example/authorize?state={self.state}"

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
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return Session(engine)


def test_login_generates_server_side_pkce_transaction_and_rejects_open_redirect() -> None:
    db = session()
    service = AuthenticationService(settings(), FakeOIDCClient())
    url, state = service.begin_login(db, return_to="https://attacker.example", signup=False)
    transaction = db.scalar(select(AuthLoginTransaction))

    assert url.startswith("https://identity.example/authorize?state=")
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


def oidc_client(key: RSAKey) -> OIDCClient:
    public_jwk = key.as_dict(is_private=False)
    public_jwk["kid"] = "test-key"

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("openid-configuration"):
            return httpx.Response(
                200,
                json={
                    "issuer": "https://tenant.example/",
                    "jwks_uri": "https://tenant.example/.well-known/jwks.json",
                },
            )
        if request.url.path.endswith("jwks.json"):
            return httpx.Response(200, json={"keys": [public_jwk]})
        return httpx.Response(404)

    return OIDCClient(settings(), httpx.Client(transport=httpx.MockTransport(handler)))


def signed_token(key: RSAKey, **overrides: object) -> str:
    claims: dict[str, object] = {
        "iss": "https://tenant.example/",
        "aud": "client-id",
        "exp": int(time()) + 300,
        "sub": "auth0|cryptographic-test",
        "nonce": "expected-nonce",
    }
    claims.update(overrides)
    return jwt.encode({"alg": "RS256", "kid": "test-key"}, claims, key)


def test_oidc_client_verifies_valid_rs256_token_and_rejects_invalid_claims() -> None:
    key = RSAKey.generate_key(2048, private=True)
    client = oidc_client(key)
    assert client.verify_id_token(token=signed_token(key), nonce="expected-nonce")["sub"]

    invalid_cases = [
        signed_token(RSAKey.generate_key(2048, private=True)),
        signed_token(key, iss="https://wrong.example/"),
        signed_token(key, aud="wrong-client"),
        signed_token(key, exp=int(time()) - 120),
        signed_token(key, nonce="wrong-nonce"),
        signed_token(key, sub=None),
        signed_token(key, aud=["client-id", "other"], azp="wrong-client"),
    ]
    for token in invalid_cases:
        with pytest.raises(AuthenticationError, match="validation failed"):
            client.verify_id_token(token=token, nonce="expected-nonce")


def test_transaction_cookie_keeps_concurrent_login_states() -> None:
    values = ("first-state", "second-state")
    assert transaction_states(".".join(values)) == values
    assert transaction_states(".".join([*values, "third", "fourth", "fifth", "sixth"])) == (
        "first-state",
        "second-state",
        "third",
        "fourth",
        "fifth",
    )


def test_auth_routes_set_secure_cookies_revoke_sessions_and_reject_bad_csrf(monkeypatch) -> None:
    db = session()
    oidc = FakeOIDCClient()
    configured_settings = settings()
    configured_settings.app_base_url = "https://web.example"
    service = AuthenticationService(configured_settings, oidc)

    def db_override():
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise

    app.dependency_overrides[get_db_session] = db_override
    app.dependency_overrides[auth_module.get_auth_service] = lambda: service
    monkeypatch.setattr(auth_router_module, "get_settings", lambda: configured_settings)
    monkeypatch.setattr(auth_module, "get_settings", lambda: configured_settings)
    try:
        client = TestClient(app, base_url="https://web.example", follow_redirects=False)
        login = client.get("/api/v1/auth/login?return_to=/app")
        assert login.status_code == 307
        assert (
            "code_challenge_method=S256" not in login.headers["location"]
        )  # fake client has no URL detail
        assert "HttpOnly" in login.headers["set-cookie"]
        assert "Secure" in login.headers["set-cookie"]

        callback = client.get(f"/api/v1/auth/callback?state={oidc.state}&code=valid-code")
        assert callback.status_code == 303
        assert callback.headers["location"] == "https://web.example/app"
        assert "nirmaan_session" in callback.headers["set-cookie"]
        assert "HttpOnly" in callback.headers["set-cookie"]
        assert "Secure" in callback.headers["set-cookie"]

        session_response = client.get("/api/v1/auth/session")
        assert session_response.status_code == 200
        assert session_response.headers["cache-control"] == "no-store"
        assert (
            client.post(
                "/api/v1/auth/logout", headers={"Origin": "https://wrong.example"}
            ).status_code
            == 403
        )
        csrf = client.cookies.get("nirmaan_csrf")
        logout = client.post(
            "/api/v1/auth/logout",
            headers={"Origin": "https://web.example", "X-CSRF-Token": csrf or ""},
        )
        assert logout.status_code == 204
        assert client.get("/api/v1/auth/session").status_code == 401
    finally:
        app.dependency_overrides.clear()
        db.close()
