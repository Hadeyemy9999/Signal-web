"""Heartbeat task: proves a worker is alive; /api/health reports it."""
from __future__ import annotations

from datetime import datetime, timezone

import redis

from app.config import WORKER_HEARTBEAT_KEY, get_settings
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.heartbeat.write_heartbeat")
def write_heartbeat() -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    client = redis.Redis.from_url(
        settings.redis_url, socket_connect_timeout=2, socket_timeout=2
    )
    try:
        client.set(
            WORKER_HEARTBEAT_KEY,
            now.isoformat(),
            ex=settings.heartbeat_ttl_seconds,
        )
    finally:
        client.close()
    return now.isoformat()
