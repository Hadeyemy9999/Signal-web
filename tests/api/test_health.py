"""Health endpoint tests (PLAN.md §11, §15 operational acceptance)."""
from __future__ import annotations

import asyncio

from sqlalchemy import update

from app.cache import get_redis
from app.db.models import SystemState


def test_health_is_degraded_when_worker_has_no_heartbeat(env):
    body = env["client"].get("/api/health").json()
    assert body["status"] == "degraded"
    assert body["checks"] == {"database": "ok", "worker": "stale"}
    assert body["worker_heartbeat_at"] is None
    assert body["last_data_ts"] is None
    assert body["version"] == "0.1.0"


def test_health_is_healthy_with_database_and_fresh_heartbeat(env):
    env["redis"].data["heartbeat:worker"] = "2026-12-25T12:00:00+00:00"
    body = env["client"].get("/api/health").json()
    assert body["status"] == "healthy"
    assert body["checks"] == {"database": "ok", "worker": "ok"}
    assert body["worker_heartbeat_at"] == "2026-12-25T12:00:00+00:00"


def test_health_never_raises_when_redis_is_down(env):
    class BrokenRedis:
        async def get(self, key: str):
            raise ConnectionError("redis down")

    env["app"].dependency_overrides[get_redis] = lambda: BrokenRedis()
    response = env["client"].get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["checks"]["worker"] == "unknown"
    assert body["status"] == "degraded"


def test_health_reports_paused_when_kill_switch_is_set(env):
    env["redis"].data["heartbeat:worker"] = "2026-12-25T12:00:00+00:00"

    async def engage_kill_switch() -> None:
        async with env["factory"]() as session:
            await session.execute(update(SystemState).where(SystemState.id == 1).values(kill_switch=True))
            await session.commit()

    asyncio.run(engage_kill_switch())
    body = env["client"].get("/api/health").json()
    assert body["status"] == "paused"
    assert body["checks"] == {"database": "ok", "worker": "ok"}
