# Architecture — Trading Signal Intelligence App

> **Source:** `PLAN.md` §7, §13, §16 · **Style:** Modular monolith (MVP) — explicit module boundaries, no microservices until justified.

## 1. Stack (as recommended in PLAN §7.1)

| Layer | Choice |
|---|---|
| Frontend | Next.js + TypeScript |
| UI | Tailwind CSS + shadcn/ui; TradingView Lightweight Charts |
| Backend API | Python FastAPI |
| Strategy/indicators | Python |
| Database | PostgreSQL (migrations mandatory) |
| Jobs | Redis + Celery; Celery Beat (or simple scheduler for earliest prototype) |
| Realtime | WebSockets or SSE |
| Notifications | Telegram Bot API; SMS provider later |
| Packaging/deploy | Docker + Docker Compose on VPS/cloud; reverse proxy for HTTPS |
| Errors | Sentry or equivalent; structured logs + health metrics |

## 2. Component flow

```
Market Data Provider(s) → Provider Adapters → Data Normalizer → Candle Store/Feed
  → Strategy Engine → Signal Validator → Signal Manager → Notification Queue → Telegram/SMS
Dashboard ← API (REST + WS/SSE) ← Postgres/Redis
Backtesting: historical path — MUST NOT share unsafe live state
```

## 3. Backend modules (PLAN §7.3)

`providers/` adapters · `market_data/` normalize/validate/store/health · `indicators/` deterministic fns · `strategies/` interface+impls+versions · `backtesting/` simulation+metrics · `signals/` candidates/validation/lifecycle/dedup · `outcomes/` expiry evaluation · `notifications/` channel iface (Telegram, SMS), retries · `monitoring/` sessions/worker health/kill-switch · `api/` REST+WS/SSE · `auth/` · `audit/` append-only events. Workers (`workers/market_monitor|signal_processor|notification_worker`) consume Redis queues; scheduler separate if needed.

## 4. Key design rules

- **Provider independence:** adapters implement [PROVIDER_ADAPTER_SPEC.md](PROVIDER_ADAPTER_SPEC.md); only officially supported methods (polling fallback with rate limits if no streaming).
- **Canonical candle:** `{provider, instrument, market_category, timeframe, timestamp(UTC), open, high, low, close, volume|null, is_complete}` — PLAN §7.5. Never assume shared calendars/boundaries across markets.
- **Determinism:** strategy output is pure function of (completed candles, params, version). Intrabar evaluation only if strategy spec explicitly permits.
- **Isolation:** backtest ≠ live (separate runs, no shared mutable state); signal store is write-path authority, dashboard is read-path.
- **Idempotency:** signal dedup key + notification idempotency key end-to-end ([SIGNAL_LIFECYCLE.md](SIGNAL_LIFECYCLE.md)).
- **Fail-safe:** data-quality lockout pauses generation; health `healthy|degraded|disconnected|paused` is first-class.

## 5. Deployment topology (PLAN §13)

Containers: `frontend`, `api`, `worker`, `scheduler` (optional split), `redis`, `postgres` (persistent volume), optional reverse proxy (HTTPS termination/routing). Automated backups, restart policies (`unless-stopped`), healthchecks, log rotation, resource monitoring. Runs unattended; dashboard mobile-accessible. Runbook: [DEPLOYMENT.md](DEPLOYMENT.md).

## 6. Repository layout (PLAN §16)

```
trading-signal-app/
├── apps/web/            ├── packages/shared-types/
├── services/api/        ├── tests/{unit,integration,strategy,backtesting}/
├── workers/{market_monitor,signal_processor,notification_worker}/
├── docs/                ├── infra/{docker,deployment}/
├── scripts/             ├── .env.example  .gitignore  docker-compose.yml  README.md
```
Adjustments allowed if boundaries preserved and explained.

## 7. Data & realtime

Schema: [DATABASE.md](DATABASE.md). API contracts: [API_SPEC.md](API_SPEC.md). Dashboard live updates via SSE (preferred: simple, unidirectional) or WebSocket if bidirectional control needed; polling fallback for last-data timestamp.

## 8. Cross-cutting

AuthN/Z on all state-changing endpoints ([SECURITY.md](SECURITY.md)); structured logging with secret/phone redaction; Sentry; audit log append-only; config via env/secrets, never DB columns for secrets.
