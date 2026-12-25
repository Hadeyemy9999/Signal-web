"""Append-only audit trail helper (PLAN.md §7.3, §12)."""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import AuditLog

#: Keys that must never be written to audit detail (docs/SECURITY.md).
_REDACTED_KEYS = {"password", "token", "secret", "api_key", "phone"}


def _redact(detail: dict | None) -> dict:
    if not detail:
        return {}
    return {
        key: ("[redacted]" if key.lower() in _REDACTED_KEYS else value)
        for key, value in detail.items()
    }


def add_audit(
    session: AsyncSession,
    *,
    actor: str,
    action: str,
    entity: str | None = None,
    entity_id: str | None = None,
    detail: dict | None = None,
) -> AuditLog:
    """Stage an audit row on the caller's transaction (caller commits)."""
    row = AuditLog(
        actor=actor,
        action=action,
        entity=entity,
        entity_id=entity_id,
        detail=_redact(detail),
    )
    session.add(row)
    return row
