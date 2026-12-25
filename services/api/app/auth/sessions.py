"""Signed, expiring session tokens carried in an HttpOnly cookie."""
from __future__ import annotations

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.config import Settings

_SALT = "tsi.session.v1"


def _serializer(settings: Settings) -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(settings.secret_key, salt=_SALT)


def issue_session_token(settings: Settings, *, user_id: str, csrf: str) -> str:
    return _serializer(settings).dumps({"uid": user_id, "csrf": csrf})


def read_session_token(settings: Settings, token: str) -> dict | None:
    try:
        payload = _serializer(settings).loads(
            token, max_age=settings.session_ttl_hours * 3600
        )
    except (SignatureExpired, BadSignature):
        return None
    if not isinstance(payload, dict) or "uid" not in payload or "csrf" not in payload:
        return None
    return payload
