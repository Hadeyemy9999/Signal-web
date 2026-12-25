"""Fixtures for API tests: FastAPI app + in-memory-equivalent SQLite + fake Redis."""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pytest

API_ROOT = Path(__file__).resolve().parents[2] / "services" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine  # noqa: E402
from sqlalchemy.pool import NullPool  # noqa: E402

from app.auth.security import hash_password  # noqa: E402
from app.cache import get_redis  # noqa: E402
from app.config import Settings, get_settings  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.models import SystemState, User  # noqa: E402
from app.db.session import get_session  # noqa: E402
from app.main import create_app  # noqa: E402

OWNER_EMAIL = "owner@example.com"
OWNER_PASSWORD = "correct-horse-battery"


class FakeRedis:
    """Just enough of redis.asyncio.Redis for the health check."""

    def __init__(self) -> None:
        self.data: dict[str, str] = {}

    async def get(self, key: str) -> str | None:
        return self.data.get(key)


def login(client: TestClient, email: str = OWNER_EMAIL, password: str = OWNER_PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


@pytest.fixture()
def env(tmp_path):
    settings = Settings(
        secret_key="test-secret-key-not-for-production",
        cookie_secure=False,
        login_max_attempts=3,
        login_window_seconds=300,
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'test.db'}",
        redis_url="redis://unused:6379/0",
    )
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async def prepare() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with factory() as session:
            session.add(
                User(
                    email=OWNER_EMAIL,
                    password_hash=hash_password(OWNER_PASSWORD, iterations=1_000),
                    timezone="Africa/Lagos",
                )
            )
            session.add(SystemState(id=1))
            await session.commit()

    asyncio.run(prepare())

    app = create_app(settings)
    redis_stub = FakeRedis()

    async def override_session():
        async with factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_redis] = lambda: redis_stub
    app.dependency_overrides[get_settings] = lambda: settings

    with TestClient(app) as client:
        yield {
            "client": client,
            "app": app,
            "factory": factory,
            "redis": redis_stub,
            "settings": settings,
        }

    asyncio.run(engine.dispose())
