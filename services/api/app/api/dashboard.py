"""Dashboard summary endpoint (PLAN.md §9)."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.health import build_health
from app.auth.deps import get_current_user
from app.cache import get_redis
from app.config import Settings, get_settings
from app.db.models import User
from app.db.session import get_session

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard/summary")
async def dashboard_summary(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
    redis=Depends(get_redis),
    settings: Settings = Depends(get_settings),
) -> dict:
    """Phase 1 summary: real system health; later-phase sections report availability.

    Nothing here is simulated: sections whose module has not shipped yet say
    ``available: false`` instead of showing invented numbers.
    """
    health = await build_health(session, redis, settings)
    return {
        "system": {
            "status": health["status"],
            "checks": health["checks"],
            "worker_heartbeat_at": health["worker_heartbeat_at"],
            "last_data_ts": health["last_data_ts"],
            "app_version": health["version"],
        },
        "monitoring": {"available": False, "state": "not_configured"},
        "markets": {"available": False, "configured": 0},
        "signals": {"available": False, "total": 0, "last_24h": 0},
        "recent_signals": [],
        "user": {"timezone": user.timezone},
    }
