# Trading Signal Intelligence App ("Signal Desk")

A personal, **signal-only** market-monitoring app. It reads free 1-minute candles from Deriv's
public API, evaluates a deterministic strategy (starting with the **15 EMA × 50 EMA crossover**),
records validated signals, sends **Telegram** alerts, and tracks each signal's 15-minute outcome.

**It never places trades, holds funds or asks for broker credentials.** Every alert is
informational; the owner makes every decision.

The full blueprint lives in [`PLAN.md`](PLAN.md); the technical doc pack is in [`docs/`](docs/README.md).

---

## Status

| Phase | Scope | State |
|---|---|---|
| 0 | Requirements, decisions, design docs | Done — 5 owner decisions still open ([docs/DECISIONS.md](docs/DECISIONS.md)) |
| 1 | Foundation: auth, health, dashboard shell, Celery heartbeat, Docker | **Done (this repository state)** |
| 2 | Deriv market-data adapter, symbol verification, candle storage | Next |
| 3 | Backtesting engine + strategy evidence | Planned |
| 4 | Signal validation, lifecycle, outcomes | Planned |
| 5 | Telegram alerts | Planned |
| 6 | Analytics, settings, charting | Planned |

What exists right now:

- **Strategy engine** (`services/api/app/strategies/`, `app/indicators/`, `app/market_data/`) —
  tested, but not yet wired to live data.
- **API** (`services/api/`) — FastAPI: owner login with signed session cookie + CSRF, login rate
  limiting, audit log, `/api/health`, `/api/dashboard/summary`, baseline Alembic migration
  (`users`, `audit_logs`, `system_state`).
- **Worker + scheduler** — Celery on Redis; a beat task writes the worker heartbeat every 20 s.
- **Web** (`apps/web/`) — Next.js 15 dashboard shell: login, overview (real system health),
  six later-phase pages that are **labelled placeholders, not simulated data**.
- **Deployment** — `docker-compose.yml` with Postgres 16, Redis 7, API, worker, scheduler, web.
- **Owner CLI** — `scripts/create_owner.py`.

Not built yet: anything that touches live market data, signals, Telegram or charts. Those arrive
in Phases 2–6.

---

## Quickstart (Docker Compose)

Requirements: Docker Engine with Compose v2.

```bash
cp .env.example .env
# Generate a real session secret and paste it into SECRET_KEY in .env
openssl rand -hex 32

docker compose up --build -d      # starts postgres, redis, api (+ migration), worker, scheduler, web

# Create the single owner account (password is prompted, never stored in plain text)
docker compose exec api python scripts/create_owner.py \
  --email you@example.com --timezone Africa/Lagos
```

Open <http://localhost:3000>, sign in, and you land on the overview page.

- API health: <http://localhost:8000/api/health> (also proxied at <http://localhost:3000/api/health>).
  `healthy` requires Postgres reachable **and** a fresh worker heartbeat (first one arrives within
  ~20 s of the scheduler starting).
- Reset the owner password later:
  `docker compose exec api python scripts/create_owner.py --email you@example.com --reset-password`.
- Logs: `docker compose logs -f api worker scheduler web`.

Before exposing this beyond your own machine, read [`docs/SECURITY.md`](docs/SECURITY.md) and
[`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) — set `COOKIE_SECURE=true`, serve over HTTPS through a
reverse proxy, and remove the published `8000`/`3000` ports.

---

## Running without Docker (development)

Backend (Python ≥ 3.11):

```bash
cd services/api
pip install -e ".[dev]"
alembic upgrade head          # needs DATABASE_URL pointing at a running Postgres
uvicorn app.main:app --reload --port 8000
```

Frontend (Node 22):

```bash
cd apps/web
npm install
API_INTERNAL_URL=http://localhost:8000 npm run dev   # http://localhost:3000
```

Worker and scheduler (each needs `REDIS_URL`):

```bash
cd services/api
celery -A app.workers.celery_app:celery_app worker -l info
celery -A app.workers.celery_app:celery_app beat -l info
```

---

## Tests

| Suite | Command | Needs | Last result |
|---|---|---|---|
| Strategy engine | `python3 -m unittest discover -s tests/strategy -t tests/strategy` | Python stdlib only | 46 passed |
| API | `pip install -e ".[dev]"` (in `services/api`), then `python -m pytest tests/api -q` from the repo root | SQLite + fake Redis, no services | 14 passed |

API tests cover health states (healthy/degraded/paused, Redis down), login success and failure,
unknown email, case-insensitive email, the HttpOnly cookie, CSRF enforcement on logout, tampered
cookies, rate limiting, audit entries and the honest dashboard placeholders.

The frontend production build (`npm run build` in `apps/web`) is verified.

Not yet verified anywhere: running the stack in Docker, the Alembic migration against a real
Postgres instance, and connectivity to `wss://ws.derivws.com` (blocked on the build network; checked
on your server when the Phase 2 adapter is added).

---

## Repository layout

```
PLAN.md                      source blueprint (phases, acceptance criteria)
docs/                        technical doc pack (PRD, architecture, DB, API, security, …)
services/api/
  app/
    main.py config.py cache.py audit.py
    api/                     health, dashboard summary
    auth/                    password hashing, signed sessions, CSRF, rate limit, routes
    db/                      SQLAlchemy models + async session
    indicators/              EMA
    market_data/             canonical Candle type, timeframes
    strategies/              Strategy contract, StrategyBox registry, scanner, EMA 15/50
    workers/                 Celery app + heartbeat task
  migrations/                Alembic (0001_foundation)
  alembic.ini  pyproject.toml
apps/web/                    Next.js 15 dashboard (App Router, Tailwind v4)
  src/app/                   login, (dashboard)/overview + 6 placeholder pages, /api proxy
  src/components/  src/lib/
infra/docker/                Dockerfile.api, Dockerfile.web
scripts/create_owner.py      owner account CLI
tests/strategy/  tests/api/
docker-compose.yml  .env.example  .gitignore  .dockerignore
```

## Key documents

- [docs/README.md](docs/README.md) — index of the doc pack
- [docs/DECISIONS.md](docs/DECISIONS.md) — D-01…D-12 register and what is still open
- [docs/strategies/EMA_15_50_CROSSOVER_1M.md](docs/strategies/EMA_15_50_CROSSOVER_1M.md) — strategy spec (stage: `testing`)
- [docs/PROVIDER_DECISION_TRADINGVIEW.md](docs/PROVIDER_DECISION_TRADINGVIEW.md) — why Deriv is the data source
- [PLAN.md](PLAN.md) — the original phase plan

## Open decisions before later phases

- **D-05** Telegram destination (chat id) — needed for Phase 5.
- **D-08** hosting / budget — needed before anything runs 24/7.
- **D-09** display timezone — default used so far is `Africa/Lagos` at account creation.
- **D-10** outcome rules — assistant defaults proposed in `docs/DECISIONS.md`, owner confirmation pending.
- **D-11** paper-trading duration before live alerting.

The Phase 2 adapter will first check Deriv's `active_symbols` for the eight chosen instruments from
the server that will run the app.
