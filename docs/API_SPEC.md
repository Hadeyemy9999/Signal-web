# API Specification — Trading Signal Intelligence App

> **Source:** `PLAN.md` §9 · Base `/api` · auth required on all state-changing endpoints · pagination/filtering/validation/rate-limiting everywhere. Timestamps ISO-8601 UTC with `Z`.

## Conventions
Errors: `{error:{code,message,details}}` (401/403/404/409/422/429/502-provider). Lists: `?page&page_size&sort&order` → `{items,total,page,page_size}`. Query filters mirror dashboard needs (instrument, timeframe, status, direction, from/to).

## Endpoints

### Health & dashboard
| Method & path | Purpose |
|---|---|
| `GET /api/health` | Liveness + `{status: healthy\|degraded\|disconnected\|paused, last_data_ts, worker_ok}` |
| `GET /api/dashboard/summary` | Status, active markets, recent signals, headline stats |
| `GET /api/settings` · `PATCH /api/settings` | Timezone, quiet hours, preferences (never secrets) |

### Providers & instruments
`GET|POST /api/providers` · `POST /api/providers/{id}/test` (health_check) · `GET|POST /api/instruments`

### Monitoring
`GET /api/monitoring/sessions` · `POST /api/monitoring/start` `{instrument_ids,timeframe,strategy_version_id}` · `POST /api/monitoring/stop` · `GET /api/monitoring/status` · `POST /api/monitoring/pause` · `POST /api/monitoring/kill-switch` (owner-only; stops generation+notifications)

### Strategies & backtests
`GET|POST /api/strategies` · `GET /api/strategies/{id}` · `POST /api/strategies/{id}/versions` · `PATCH /api/strategy-versions/{id}/status` (approve needs test evidence refs) · `POST /api/strategies/{id}/backtests` `{version_id,from,to,...}` → run · `GET /api/backtests/{id}` (status + metrics: n, win/loss/neutral, expectancy w/ payout assumption, max loss streak)

### Signals & analytics
`GET /api/signals?filters` · `GET /api/signals/{id}` (incl. snapshot, result) · `GET /api/signals/{id}/events` · `GET /api/analytics/summary` · `GET /api/analytics/by-market` · `GET /api/analytics/by-strategy`

### Notifications
`GET /api/notifications/channels` · `PATCH /api/notifications/channels/{id}` `{enabled}` · `POST /api/notifications/telegram/test` · `POST /api/notifications/sms/test` · `GET /api/notifications/attempts?signal_id=`

### Realtime
`GET /api/stream` (SSE: `signal.created|signal.updated|health.changed|monitoring.changed`; `Last-Event-ID` resume) — fallback WS if bidirectional needed. Auth via cookie/header; heartbeat comment every 15s.

## Rules
Idempotent POST starts (409 if already running); all mutations audit-logged; response objects never include secret values or full phone numbers (masked `+234•••1234`); OpenAPI generated from FastAPI and treated as contract — frontend types from it (`packages/shared-types`).
