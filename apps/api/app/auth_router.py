from __future__ import annotations

from typing import Annotated
from urllib.parse import urljoin

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from fastapi.responses import RedirectResponse

from app.auth import (
    AuthenticationError,
    AuthenticationService,
    DatabaseSession,
    RequestContext,
    get_auth_service,
    get_request_context,
    transaction_states,
)
from app.config import get_settings

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])


def _cookie_secure(request: Request) -> bool:
    """Use only trusted request or configured application URL information for Secure cookies."""
    settings = get_settings()
    return request.url.scheme == "https" or (settings.app_base_url or "").startswith("https://")


def _set_transaction_cookie(response: Response, request: Request, states: tuple[str, ...]) -> None:
    settings = get_settings()
    if not states:
        response.delete_cookie(
            settings.auth_transaction_cookie_name,
            path="/",
            secure=_cookie_secure(request),
            httponly=True,
            samesite="lax",
        )
        return
    response.set_cookie(
        settings.auth_transaction_cookie_name,
        ".".join(states[-5:]),
        max_age=settings.auth_transaction_ttl_minutes * 60,
        httponly=True,
        secure=_cookie_secure(request),
        samesite="lax",
        path="/",
    )


def _clear_auth_cookies(response: Response, request: Request) -> None:
    settings = get_settings()
    secure = _cookie_secure(request)
    for name, http_only in (
        (settings.auth_session_cookie_name, True),
        (settings.auth_csrf_cookie_name, False),
        (settings.auth_transaction_cookie_name, True),
    ):
        response.delete_cookie(name, path="/", secure=secure, httponly=http_only, samesite="lax")


@router.get("/login", status_code=status.HTTP_307_TEMPORARY_REDIRECT)
def login(
    request: Request,
    db: DatabaseSession,
    service: Annotated[AuthenticationService, Depends(get_auth_service)],
    return_to: str | None = Query(default=None, max_length=512),
    signup: bool = False,
) -> Response:
    try:
        authorization_url, transaction = service.begin_login(db, return_to=return_to, signup=signup)
    except (AuthenticationError, RuntimeError) as error:
        raise HTTPException(status_code=503, detail="Authentication is unavailable") from error
    response = RedirectResponse(authorization_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
    current = transaction_states(request.cookies.get(get_settings().auth_transaction_cookie_name))
    _set_transaction_cookie(
        response,
        request,
        tuple(value for value in current if value != transaction) + (transaction,),
    )
    return response


@router.get("/callback")
def callback(
    request: Request,
    db: DatabaseSession,
    service: Annotated[AuthenticationService, Depends(get_auth_service)],
    state: str | None = Query(default=None, min_length=20, max_length=512),
    code: str | None = Query(default=None, min_length=1, max_length=4096),
    error: str | None = Query(default=None, max_length=128),
) -> Response:
    current = transaction_states(request.cookies.get(get_settings().auth_transaction_cookie_name))
    remaining = tuple(value for value in current if value != state)
    if error or not state or not code:
        response = RedirectResponse(
            urljoin((get_settings().app_base_url or "") + "/", "login?error=authentication_failed"),
            status_code=303,
        )
        _set_transaction_cookie(response, request, remaining if state else ())
        return response
    try:
        _, raw_session, csrf_token, return_to = service.complete_login(
            db,
            state=state,
            transaction_cookie=request.cookies.get(get_settings().auth_transaction_cookie_name),
            code=code,
        )
    except AuthenticationError:
        response = RedirectResponse(
            urljoin((get_settings().app_base_url or "") + "/", "login?error=authentication_failed"),
            status_code=303,
        )
        _set_transaction_cookie(response, request, remaining)
        return response
    settings = get_settings()
    response = RedirectResponse(
        urljoin(settings.app_base_url.rstrip("/") + "/", return_to.lstrip("/")), status_code=303
    )
    secure = _cookie_secure(request)
    response.set_cookie(
        settings.auth_session_cookie_name,
        raw_session,
        max_age=settings.auth_session_ttl_minutes * 60,
        httponly=True,
        secure=secure,
        samesite="lax",
        path="/",
    )
    response.set_cookie(
        settings.auth_csrf_cookie_name,
        csrf_token,
        max_age=settings.auth_session_ttl_minutes * 60,
        httponly=False,
        secure=secure,
        samesite="lax",
        path="/",
    )
    _set_transaction_cookie(response, request, remaining)
    return response


@router.get("/session")
def session(
    response: Response,
    context: Annotated[RequestContext, Depends(get_request_context)],
) -> dict[str, object]:
    response.headers["Cache-Control"] = "no-store"
    return {
        "user": {
            "id": str(context.user.id),
            "email": context.user.email,
            "displayName": context.user.display_name,
        },
        "onboardingRequired": True,
    }


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    context: Annotated[RequestContext, Depends(get_request_context)],
    service: Annotated[AuthenticationService, Depends(get_auth_service)],
) -> Response:
    service.validate_csrf(request, context)
    service.revoke_session(context)
    _clear_auth_cookies(response, request)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
