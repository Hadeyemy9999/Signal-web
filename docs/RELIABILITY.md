# Reliability & Safety Controls — Trading Signal Intelligence App

> **Source:** `PLAN.md` §11 · Implement **before** enabling live notifications.

## Controls checklist
- [ ] Per provider/timeframe staleness threshold (default `2×TF+30s`, configurable) → lockout + health change
- [ ] Missing/duplicate/out-of-order candle detection; suspicious-gap flag
- [ ] Signal idempotency key (UNIQUE) + notification `(signal,channel)` success uniqueness
- [ ] NTP clock sync on host; UTC-only storage; monotonic timers for scheduling
- [ ] Bounded exponential backoff (provider fetch + notifications), circuit breaker
- [ ] Provider rate-limit token bucket
- [ ] Worker heartbeat (Redis key TTL) + supervisor restart (`unless-stopped`) + dead-worker alert
- [ ] Data-integrity failure ⇒ monitoring auto-pause, status banner — never fake "no signal"
- [ ] Notification audit trail (`notification_attempts` + events)
- [ ] System status surfaced everywhere: `healthy|degraded|disconnected|paused`
- [ ] **Global kill-switch** (owner-only, audited): stops generation + dispatch immediately
- [ ] Quiet hours (configurable; suppress+record)
- [ ] Alert expiry: `valid_until` check at dispatch; stale alerts labelled non-actionable/suppressed
- [ ] Backups (scheduled pg_dump/PITR) + documented, tested restore
- [ ] Log rotation + disk/CPU/memory alerts on VPS

## Failure-mode table
| Failure | Behaviour |
|---|---|
| Provider down | health→disconnected, generation paused, dashboard banner, heartbeat alerts after threshold |
| Worker crash | restart policy + heartbeat loss visible; queued jobs replay idempotently (no dup signals/notifications) |
| Telegram 5xx | backoff retries ≤ `valid_until`, then `notification_failed` event |
| DB down | API health→degraded banner; workers buffer? No — fail loudly, retry with backoff, never drop audit silently |
| Clock skew >5s | validator warns/blocks (`MISALIGNED_TS` risk) — flag in health |
