"""Celery application: Redis broker, UTC, periodic heartbeat (PLAN.md §7.1, §11).

Run locally:
    celery -A app.workers.celery_app:celery_app worker -l info
    celery -A app.workers.celery_app:celery_app beat -l info
"""
from __future__ import annotations

from celery import Celery
from celery.schedules import schedule

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "trading_signal_app",
    broker=settings.redis_url,
    include=["app.workers.heartbeat"],
)
celery_app.conf.update(
    timezone="UTC",
    enable_utc=True,
    task_ignore_result=True,
    worker_hijack_root_logger=False,
    broker_connection_retry_on_startup=True,
    beat_schedule={
        "worker-heartbeat": {
            "task": "app.workers.heartbeat.write_heartbeat",
            "schedule": schedule(run_every=20.0),
        },
    },
)
