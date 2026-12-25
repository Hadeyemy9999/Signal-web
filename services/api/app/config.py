"""Application settings loaded from environment variables (never committed)."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

#: Redis key written by the Celery heartbeat task and read by /api/health.
WORKER_HEARTBEAT_KEY = "heartbeat:worker"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    app_name: str = "Trading Signal Intelligence API"
    app_env: str = "development"
    app_version: str = "0.1.0"

    # Security — SECRET_KEY must be overridden in every real deployment.
    secret_key: str = "dev-insecure-secret-change-me"
    session_cookie_name: str = "tsi_session"
    session_ttl_hours: int = 12
    cookie_secure: bool = False  # true in production (HTTPS)
    cors_origins: str = "http://localhost:3000"

    # Infrastructure
    database_url: str = "postgresql+asyncpg://signals:signals@postgres:5432/signals"
    redis_url: str = "redis://redis:6379/0"
    heartbeat_ttl_seconds: int = 60

    # Login protection (per client IP, fixed window)
    login_max_attempts: int = 10
    login_window_seconds: int = 300

    # Deriv public market-data API (Phase 2). No token needed for market data;
    # these values are not secrets.
    deriv_app_id: str = "1089"
    deriv_api_url: str = "wss://ws.derivws.com/websockets/v3"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() in ("production", "prod")


@lru_cache
def get_settings() -> Settings:
    return Settings()
