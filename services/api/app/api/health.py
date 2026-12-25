"""Health endpoint and shared health calculation (PLAN.md §11)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.cache import get_redis
from app.config import WORKER_HEARTBEAT_KEY, Settings, get_settings
from app.db.session import get_session

router = APIRouter(tags=["health"])


async def build_health(session: AsyncSession, redis, settings: Settings) -> dict:
    """Combine database, worker heartbeat and pause state into one status.

    Status is never optimistic: an unreachable database or a missing worker
    heartbeat reports ``degraded``. Market-data freshness joins this when the
    Deriv adapter lands in Phase 2 (``last_data_ts`` stays null until then).
    """
    try:
        await session.execute(text("SELECT 1"))
        database = "ok"
    except Exception:  # noqa: BLE001 - health must never raise
        database = "error"

    heartbeat_at: str | None = None
    try:
        heartbeat_at = await redis.get(WORKER_HEARTBEAT_KEY)
        worker = "ok" if heartbeat_at else "stale"
    except Exception:  # noqa: BLE001
        worker = "unknown"

    paused = False
    try:
        from app.db.models import SystemState

        state = await session.get(SystemState, 1)
        if state is not None:
            paused = bool(state.global_pause or state.kill_switch)
    except Exception:  # noqa: BLE001
        paused = False

    if paused:
        status = "paused"
    elif database == "ok" and worker == "ok":
        status = "healthy"
    else:
        status = "degraded"

    return {
        "status": status,
        "checks": {"database": database, "worker": worker},
        "worker_heartbeat_at": heartbeat_at,
        "last_data_ts": None,
        "version": settings.app_version,
    }


@router.get("/health")
async def health(
    session: AsyncSession = Depends(get_session),
    redis=Depends(get_redis),
    settings: Settings = Depends(get_settings),
) -> dict:
    return await build_health(session, redis, settings)
