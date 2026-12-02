"""OIDC authentication, local opaque sessions, and request dependencies."""

from __future__ import annotations

import base64
import hashlib
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any
from urllib.parse import urlencode, urljoin, urlparse

import httpx
from fastapi import Depends, HTTPException, Request, status
from joserfc import jwt
from joserfc.jwk import KeySet
from joserfc.jwt import JWTClaimsRegistry
from sqlalchemy import delete, or_, select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db import get_db_session
from app.models import AuthLoginTransaction, AuthSession, ExternalIdentity, User


class AuthenticationError(Exception):
    """Safe authentication failure; its text is never provider or token detail."""


def _now() -> datetime:
    return datetime.now(UTC)


def _is_expired(value: datetime) -> bool:
    """SQLite test databases can return naive values despite timezone-aware columns."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value <= _now()


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _random_urlsafe(bytes_count: int = 32) -> str:
    return secrets.token_urlsafe(bytes_count)


def _pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def transaction_states(cookie_value: str | None) -> tuple[str, ...]:
    """Return a bounded set of opaque state values held by the browser transaction cookie."""
    if not cookie_value:
        return ()
    return tuple(value for value in cookie_value.split(".") if value)[:5]


def safe_return_to(value: str | None, settings: Settings) -> str:
    """Allow only same-origin relative application paths; prevent open redirects."""
    if not value or not value.startswith("/") or value.startswith("//") or "\\" in value:
        return "/app"
    parsed = urlparse(value)
    if parsed.scheme or parsed.netloc:
        return "/app"
    return value


@dataclass(frozen=True)
class RequestContext:
    user: User
    session: AuthSession
    request_id: str | None


class OIDCClient:
    """Small standard-OIDC client; Auth0 specifics stay in environment configuration."""

    def __init__(self, settings: Settings, http_client: httpx.Client | None = None) -> None:
        self.settings = settings
        self._http_client = http_client or httpx.Client(timeout=10.0, follow_redirects=False)

    def discovery(self) -> dict[str, Any]:
        try:
            response = self._http_client.get(
                urljoin(self.settings.auth0_issuer, ".well-known/openid-configuration")
            )
            response.raise_for_status()
            data = response.json()
        except (httpx.HTTPError, ValueError) as error:
            raise AuthenticationError("Identity provider is unavailable") from error
        if data.get("issuer") != self.settings.auth0_issuer:
            raise AuthenticationError("Identity provider configuration is invalid")
        return data

    def authorization_url(self, *, state: str, nonce: str, verifier: str, signup: bool) -> str:
        discovery = self.discovery()
        parameters = {
            "response_type": "code",
            "client_id": self.settings.auth0_client_id,
            "redirect_uri": self.settings.auth0_callback_url,
            "scope": "openid profile email",
            "state": state,
            "nonce": nonce,
            "code_challenge": _pkce_challenge(verifier),
            "code_challenge_method": "S256",
            "audience": self.settings.auth0_audience,
        }
        if signup:
            parameters["screen_hint"] = "signup"
        return f"{discovery['authorization_endpoint']}?{urlencode(parameters)}"

    def exchange_code(self, *, code: str, verifier: str) -> dict[str, Any]:
        discovery = self.discovery()
        try:
            response = self._http_client.post(
                discovery["token_endpoint"],
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": self.settings.auth0_callback_url,
                    "client_id": self.settings.auth0_client_id,
                    "code_verifier": verifier,
                },
                auth=(self.settings.auth0_client_id or "", self.settings.auth0_client_secret or ""),
            )
        except (httpx.HTTPError, KeyError) as error:
            raise AuthenticationError("Identity provider is unavailable") from error
        if response.status_code != 200:
            raise AuthenticationError("Identity provider did not accept the authorization response")
        data = response.json()
        if not isinstance(data.get("id_token"), str):
            raise AuthenticationError("Identity provider returned an invalid response")
        return data

    def verify_id_token(self, *, token: str, nonce: str) -> dict[str, Any]:
        discovery = self.discovery()
        try:
            response = self._http_client.get(discovery["jwks_uri"])
            response.raise_for_status()
            key_set = KeySet.import_key_set(response.json())
            token_data = jwt.decode(
                token,
                key_set,
                algorithms=["RS256"],
            )
            claims = token_data.claims
            JWTClaimsRegistry(
                leeway=60,
                iss={"essential": True, "value": self.settings.auth0_issuer},
                aud={"essential": True, "value": self.settings.auth0_client_id},
                exp={"essential": True},
                sub={"essential": True},
                nonce={"essential": True, "value": nonce},
            ).validate(claims)
        except Exception as error:
            raise AuthenticationError("Identity token validation failed") from error
        audience = claims.get("aud")
        if (
            isinstance(audience, list)
            and len(audience) > 1
            and claims.get("azp") != self.settings.auth0_client_id
        ):
            raise AuthenticationError("Identity token validation failed")
        return dict(claims)


class AuthenticationService:
    def __init__(self, settings: Settings, client: OIDCClient | None = None) -> None:
        self.settings = settings
        self.client = client or OIDCClient(settings)

    def begin_login(self, db: Session, *, return_to: str | None, signup: bool) -> tuple[str, str]:
        self.settings.validate_auth_configuration()
        now = _now()
        db.execute(
            delete(AuthLoginTransaction).where(
                or_(
                    AuthLoginTransaction.expires_at <= now,
                    AuthLoginTransaction.consumed_at
                    <= now - timedelta(minutes=self.settings.auth_transaction_ttl_minutes),
                )
            )
        )
        state = _random_urlsafe()
        nonce = _random_urlsafe()
        verifier = _random_urlsafe(48)
        db.add(
            AuthLoginTransaction(
                state_hash=_digest(state),
                nonce=nonce,
                code_verifier=verifier,
                return_to=safe_return_to(return_to, self.settings),
                expires_at=now + timedelta(minutes=self.settings.auth_transaction_ttl_minutes),
            )
        )
        db.flush()
        return self.client.authorization_url(
            state=state, nonce=nonce, verifier=verifier, signup=signup
        ), state

    def complete_login(
        self, db: Session, *, state: str, transaction_cookie: str | None, code: str
    ) -> tuple[AuthSession, str, str, str]:
        if not any(
            secrets.compare_digest(state, value) for value in transaction_states(transaction_cookie)
        ):
            raise AuthenticationError("Login transaction could not be verified")
        transaction = db.scalar(
            select(AuthLoginTransaction)
            .where(AuthLoginTransaction.state_hash == _digest(state))
            .with_for_update()
        )
        if not transaction or transaction.consumed_at or _is_expired(transaction.expires_at):
            raise AuthenticationError("Login transaction is invalid or expired")
        transaction.consumed_at = _now()
        tokens = self.client.exchange_code(code=code, verifier=transaction.code_verifier)
        claims = self.client.verify_id_token(token=tokens["id_token"], nonce=transaction.nonce)
        email = claims.get("email")
        if not isinstance(email, str) or claims.get("email_verified") is not True:
            raise AuthenticationError("A verified email address is required")
        subject = claims.get("sub")
        if not isinstance(subject, str) or not subject:
            raise AuthenticationError("Identity token validation failed")
        identity = db.scalar(
            select(ExternalIdentity).where(
                ExternalIdentity.provider == self.settings.auth0_issuer,
                ExternalIdentity.subject == subject,
            )
        )
        if identity:
            user = db.get(User, identity.user_id)
            if not user:
                raise AuthenticationError("Identity account is unavailable")
        else:
            # Email is never used to find/link a user. The unique e-mail constraint can surface an
            # explicit conflict, but it must not be converted into account linking.
            if db.scalar(select(User.id).where(User.email == email)):
                raise AuthenticationError("This email is already associated with another identity")
            display_name = claims.get("name") if isinstance(claims.get("name"), str) else email
            user = User(external_subject=subject, email=email, display_name=display_name[:200])
            db.add(user)
            db.flush()
            db.add(
                ExternalIdentity(
                    user_id=user.id, provider=self.settings.auth0_issuer, subject=subject
                )
            )
        if user.status != "active":
            raise AuthenticationError("This account is unavailable")
        raw_session = _random_urlsafe(32)
        csrf_token = _random_urlsafe(32)
        session = AuthSession(
            user_id=user.id,
            token_hash=_digest(raw_session),
            expires_at=_now() + timedelta(minutes=self.settings.auth_session_ttl_minutes),
            device_metadata={"csrf_hash": _digest(csrf_token)},
        )
        db.add(session)
        db.flush()
        return session, raw_session, csrf_token, transaction.return_to

    def get_context(
        self, db: Session, raw_session: str | None, request_id: str | None
    ) -> RequestContext:
        if not raw_session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required"
            )
        session = db.scalar(
            select(AuthSession).where(AuthSession.token_hash == _digest(raw_session))
        )
        if not session or session.revoked_at or _is_expired(session.expires_at):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required"
            )
        user = db.get(User, session.user_id)
        if not user or user.status != "active":
            if session:
                session.revoked_at = _now()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required"
            )
        return RequestContext(user=user, session=session, request_id=request_id)

    def revoke_session(self, context: RequestContext) -> None:
        context.session.revoked_at = _now()

    def validate_csrf(self, request: Request, context: RequestContext) -> None:
        origin = request.headers.get("origin")
        expected_origin = (self.settings.app_base_url or "").rstrip("/")
        csrf_token = request.headers.get("X-CSRF-Token")
        expected_hash = (context.session.device_metadata or {}).get("csrf_hash")
        if (
            origin != expected_origin
            or not isinstance(csrf_token, str)
            or _digest(csrf_token) != expected_hash
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="CSRF validation failed"
            )


SettingsDependency = Annotated[Settings, Depends(get_settings)]
DatabaseSession = Annotated[Session, Depends(get_db_session)]


def get_auth_service(settings: SettingsDependency) -> AuthenticationService:
    return AuthenticationService(settings)


def get_request_context(
    request: Request,
    db: DatabaseSession,
    service: Annotated[AuthenticationService, Depends(get_auth_service)],
) -> RequestContext:
    settings = get_settings()
    return service.get_context(
        db,
        request.cookies.get(settings.auth_session_cookie_name),
        request.headers.get("X-Request-ID"),
    )
