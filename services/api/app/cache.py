"""Redis client dependency (queue, heartbeat and short-lived coordination)."""
from __future__ import annotations

from collections.abc import AsyncIterator

from redis.asyncio import Redis

from app.config import get_settings


async def get_redis() -> AsyncIterator[Redis]:
    client = Redis.from_url(
        get_settings().redis_url,
        decode_responses=True,
        socket_connect_timeout=1,
        socket_timeout=1,
    )
    try:
        yield client
    finally:
        await client.aclose()
