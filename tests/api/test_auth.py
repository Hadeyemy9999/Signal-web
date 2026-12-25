"""Auth, session, CSRF, rate-limit, audit and dashboard-summary tests."""
from __future__ import annotations

import asyncio

from fastapi.testclient import TestClient

from conftest import OWNER_EMAIL, OWNER_PASSWORD, login

# Re-import inside tests via conftest isn't needed; fixtures come from conftest.


def _audit_actions(env) -> list[str]:
    from sqlalchemy import select

    from app.db.models import AuditLog

    async def read() -> list[str]:
        async with env["factory"]() as session:
            rows = await session.execute(select(AuditLog.action))
            return [row[0] for row in rows]

    return asyncio.run(read())


def test_dashboard_summary_requires_login(env):
    response = env["client"].get("/api/dashboard/summary")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


def test_me_requires_login(env):
    response = env["client"].get("/api/auth/me")
    assert response.status_code == 401


def test_login_rejects_wrong_password_and_records_audit(env):
    response = login(env["client"], password="wrong-password")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_credentials"
    assert "tsi_session" not in env["client"].cookies
    assert "auth.login_failed" in _audit_actions(env)


def test_login_rejects_unknown_email(env):
    response = login(env["client"], email="nobody@example.com")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_credentials"


def test_login_accepts_email_case_insensitively(env):
    response = login(env["client"], email="OWNER@Example.com ")
    assert response.status_code == 200
    assert response.json()["user"]["email"] == OWNER_EMAIL


def test_login_sets_httponly_cookie_and_me_returns_user_and_csrf(env):
    response = login(env["client"])
    assert response.status_code == 200
    body = response.json()
    assert body["user"]["email"] == OWNER_EMAIL
    assert body["user"]["timezone"] == "Africa/Lagos"
    assert len(body["csrf"]) >= 24
    assert "tsi_session" in env["client"].cookies

    cookie_header = response.headers["set-cookie"].lower()
    assert "httponly" in cookie_header
    assert "samesite=lax" in cookie_header

    me = env["client"].get("/api/auth/me")
    assert me.status_code == 200
    assert me.json()["user"]["email"] == OWNER_EMAIL
    assert me.json()["csrf"] == body["csrf"]
    assert "auth.login" in _audit_actions(env)


def test_dashboard_summary_returns_real_health_and_honest_placeholders(env):
    env["redis"].data["heartbeat:worker"] = "2026-12-25T12:00:00+00:00"
    assert login(env["client"]).status_code == 200

    response = env["client"].get("/api/dashboard/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["system"]["status"] == "healthy"
    assert body["system"]["checks"] == {"database": "ok", "worker": "ok"}
    assert body["system"]["last_data_ts"] is None
    assert body["monitoring"] == {"available": False, "state": "not_configured"}
    assert body["signals"] == {"available": False, "total": 0, "last_24h": 0}
    assert body["recent_signals"] == []
    assert body["user"]["timezone"] == "Africa/Lagos"


def test_logout_requires_csrf_header_and_clears_session(env):
    csrf = login(env["client"]).json()["csrf"]

    without_header = env["client"].post("/api/auth/logout")
    assert without_header.status_code == 403
    assert without_header.json()["error"]["code"] == "csrf_failed"

    wrong_header = env["client"].post("/api/auth/logout", headers={"X-CSRF-Token": "nope"})
    assert wrong_header.status_code == 403

    ok = env["client"].post("/api/auth/logout", headers={"X-CSRF-Token": csrf})
    assert ok.status_code == 200
    assert ok.json() == {"ok": True}
    assert env["client"].get("/api/auth/me").status_code == 401
    assert "auth.logout" in _audit_actions(env)


def test_login_is_rate_limited_after_configured_attempts(env):
    # settings: login_max_attempts = 3
    for _ in range(3):
        assert login(env["client"], password="wrong").status_code == 401
    blocked = login(env["client"], password="wrong")
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "rate_limited"
    # Even the correct password is refused inside the same window.
    assert login(env["client"]).status_code == 429


def test_tampered_session_cookie_is_rejected(env):
    client = TestClient(env["app"])
    client.cookies.set("tsi_session", "not-a-valid-signed-token")
    response = client.get("/api/auth/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"
