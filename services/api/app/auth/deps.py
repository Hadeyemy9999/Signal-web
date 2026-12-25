"""FastAPI dependencies for authentication and CSRF protection."""
from __future__ import annotations

import hmac
import uuid

from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.sessions import read_session_token
from app.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_session


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail={"code": "not_authenticated", "message": "Login required."},
    )


async def get_session_payload(
    request: Request, settings: Settings = Depends(get_settings)
) -> dict:
    """Decode the signed session cookie; 401 when missing/invalid/expired."""
    token = request.cookies.get(settings.session_cookie_name)
    payload = read_session_token(settings, token) if token else None
    if payload is None:
        raise _unauthorized()
    return payload


async def get_current_user(
    payload: dict = Depends(get_session_payload),
    session: AsyncSession = Depends(get_session),
) -> User:
    try:
        user_id = uuid.UUID(str(payload["uid"]))
    except (ValueError, KeyError):
        raise _unauthorized() from None
    user = await session.get(User, user_id)
    if user is None or not user.is_active:
        raise _unauthorized()
    return user


async def require_csrf(
    request: Request, payload: dict = Depends(get_session_payload)
) -> None:
    """State-changing requests must echo the session's CSRF value in a header."""
    header = request.headers.get("x-csrf-token", "")
    if not header or not hmac.compare_digest(header, str(payload.get("csrf", ""))):
        raise HTTPException(
            status_code=403,
            detail={"code": "csrf_failed", "message": "Missing or invalid CSRF token."},
        )
