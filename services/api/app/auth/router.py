"""Auth endpoints: login, logout, current user (PLAN.md §9, §12)."""
from __future__ import annotations

import secrets
import time

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit import add_audit
from app.auth.deps import get_current_user, get_session_payload, require_csrf
from app.auth.security import verify_password
from app.auth.sessions import issue_session_token
from app.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_session

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=200)


def public_user(user: User) -> dict:
    return {
        "id": str(user.id),
        "email": user.email,
        "timezone": user.timezone,
        "preferences": user.preferences or {},
    }


class LoginRateLimiter:
    """Fixed-window, per-client-IP limiter kept in process memory.

    Adequate for the single-instance MVP; swap for a Redis-backed limiter when
    the API is scaled beyond one process (docs/SECURITY.md).
    """

    def __init__(self, max_attempts: int, window_seconds: int) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._buckets: dict[str, tuple[float, int]] = {}

    def allow(self, key: str, now: float) -> bool:
        start, count = self._buckets.get(key, (now, 0))
        if now - start >= self.window_seconds:
            start, count = now, 0
        count += 1
        self._buckets[key] = (start, count)
        return count <= self.max_attempts

    def reset(self, key: str) -> None:
        self._buckets.pop(key, None)


@router.post("/login")
async def login(
    body: LoginRequest,
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> dict:
    limiter: LoginRateLimiter = request.app.state.login_limiter
    client_ip = request.client.host if request.client else "unknown"
    if not limiter.allow(client_ip, time.monotonic()):
        raise HTTPException(
            status_code=429,
            detail={
                "code": "rate_limited",
                "message": "Too many login attempts. Try again later.",
            },
        )

    email = body.email.strip().lower()
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active or not verify_password(body.password, user.password_hash):
        add_audit(session, actor=email[:320], action="auth.login_failed")
        await session.commit()
        raise HTTPException(
            status_code=401,
            detail={"code": "invalid_credentials", "message": "Invalid email or password."},
        )

    limiter.reset(client_ip)
    csrf = secrets.token_urlsafe(24)
    token = issue_session_token(settings, user_id=str(user.id), csrf=csrf)
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=settings.session_ttl_hours * 3600,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/",
    )
    add_audit(session, actor=user.email, action="auth.login", entity="user", entity_id=str(user.id))
    await session.commit()
    return {"user": public_user(user), "csrf": csrf}


@router.post("/logout", dependencies=[Depends(require_csrf)])
async def logout(
    response: Response,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> dict:
    response.delete_cookie(
        settings.session_cookie_name,
        path="/",
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
    )
    add_audit(session, actor=user.email, action="auth.logout", entity="user", entity_id=str(user.id))
    await session.commit()
    return {"ok": True}


@router.get("/me")
async def me(
    payload: dict = Depends(get_session_payload),
    user: User = Depends(get_current_user),
) -> dict:
    return {"user": public_user(user), "csrf": payload["csrf"]}
