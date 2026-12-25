# Technical Documentation Pack — Trading Signal Intelligence App

Signal-only market-monitoring & alerting system (no trade execution). Derived 1:1 from [`PLAN.md`](../PLAN.md); see [Traceability](TRACEABILITY.md) for section-by-section coverage. **Status: design pack complete; Phase 1 foundation implemented (see [Implemented so far](#implemented-so-far)). Some owner decisions remain open ([DECISIONS](DECISIONS.md)).**

## Reading order
1. [PRD](PRD.md) — product requirements & MVP success
2. [ARCHITECTURE](ARCHITECTURE.md) — stack, modules, flows, repo layout
3. [DATABASE](DATABASE.md) — schema, constraints, indexes
4. [API_SPEC](API_SPEC.md) — endpoints & realtime
5. [STRATEGY_SPEC_TEMPLATE](STRATEGY_SPEC_TEMPLATE.md) — fill per strategy version (owner approval)
6. [SIGNAL_LIFECYCLE](SIGNAL_LIFECYCLE.md) — states, reason codes, dedup, outcomes
7. [PROVIDER_ADAPTER_SPEC](PROVIDER_ADAPTER_SPEC.md) — adapter contract & acceptance
8. [NOTIFICATION_SPEC](NOTIFICATION_SPEC.md) — Telegram/SMS templates & delivery
9. [RELIABILITY](RELIABILITY.md) · [SECURITY](SECURITY.md) — controls before live alerts
10. [DEPLOYMENT](DEPLOYMENT.md) — Docker/VPS runbook
11. [TESTING](TESTING.md) — layers & §15 acceptance criteria
12. [DEVELOPMENT_PLAN](DEVELOPMENT_PLAN.md) — Phases 0–8 ordered backlog
13. [DECISIONS](DECISIONS.md) — 12 open owner decisions (blockers marked)
14. [TRACEABILITY](TRACEABILITY.md) — PLAN.md § → doc map
15. Strategy specs: [EMA_15_50_CROSSOVER_1M](strategies/EMA_15_50_CROSSOVER_1M.md) (first strategy, stage `testing`)
16. [PROVIDER_DECISION_TRADINGVIEW](PROVIDER_DECISION_TRADINGVIEW.md) — why TradingView cannot be the market-data source; options A/B/C (D-02 answered: Deriv public API)

## Implemented so far

**Strategy engine (Phase 0 groundwork)**
- `services/api/app/market_data/models.py` — canonical `Candle`, `TIMEFRAME_SECONDS`, `MarketCategory`.
- `services/api/app/indicators/ema.py` — EMA (fixed-window rule documented in the strategy spec).
- `services/api/app/strategies/` — `Strategy` contract, `StrategyBox` registry, scanning engine, EMA 15/50 crossover `1.0.0` (stage `testing`).
- Tests: `tests/strategy/` (46 passing). Demo: `python3 scripts/strategy_demo.py`.

**Phase 1 foundation (running application shell)**
- API (`services/api/`): FastAPI app with `GET /api/health`, `GET /api/dashboard/summary`, auth routes `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`. Signed HttpOnly session cookie, CSRF header check on mutating routes, in-memory login rate limiting, audit log rows for login/logout.
- DB: SQLAlchemy async models for `users`, `audit_logs`, `system_state`; Alembic baseline `0001_foundation`. Access/refresh tokens and signal tables are **not** in this migration — later phases add their own revisions.
- Owner CLI: `scripts/create_owner.py` (create or `--reset-password`; prompts for a ≥12-character password).
- Worker: Celery app on Redis; beat task `worker-heartbeat` writes `heartbeat:worker` every 20 s with a 60 s TTL, which the health check reads.
- Web (`apps/web/`): Next.js 15 App Router. `/login`, `/overview` (real health + honest placeholders), `/live-signals`, `/markets`, `/strategies`, `/history`, `/analytics`, `/settings` (all placeholders), and a same-origin `/api/*` proxy to the FastAPI service. Production build verified.
- Deployment: `infra/docker/Dockerfile.api`, `infra/docker/Dockerfile.web`, root `docker-compose.yml` (postgres, redis, api, worker, scheduler, web).
- Tests: `tests/api/` (14 passing).

**How to run:** see the root [`README.md`](../README.md) quickstart. Not yet verified: running the Compose stack, the migration against real Postgres, live Deriv WebSocket connectivity (Phase 2 first task).

## Repo-root companions
[`README.md`](../README.md) (quickstart + status), `.env.example` (config template — copy to `.env`, never commit), `PLAN.md` (source blueprint), `docker-compose.yml`.
