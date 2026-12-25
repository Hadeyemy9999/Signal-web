# Deployment Specification — Trading Signal Intelligence App

> **Source:** `PLAN.md` §13 · Docker Compose on VPS/cloud (budget/provider = DECISIONS D-08). Must run unattended with owner device offline; dashboard mobile-usable.

## 1. Containers
`frontend` (Next.js) · `api` (FastAPI/uvicorn) · `worker` (Celery market+signal) · `notification_worker` (may co-locate MVP) · `scheduler` (Beat, optional split) · `redis` (queue) · `postgres` (named volume) · `proxy` (Caddy/nginx — HTTPS termination, routes `/`→frontend, `/api`→api). All `restart: unless-stopped`, healthchecks defined, resource limits sensible.

## 2. Config & secrets
`.env` on host only (never committed): `DATABASE_URL, REDIS_URL, PROVIDER_API_KEY(S), PROVIDER_ID, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, SMS_* (later), SESSION_SECRET, SENTRY_DSN`. Template: repo-root `.env.example`. Secrets-manager upgrade path documented when VPS supports it.

## 3. Ops runbook
- **Deploy:** `git pull && docker compose up -d --build` → run Alembic migrations (`alembic upgrade head`) → verify `/api/health`.
- **Backup:** nightly `pg_dump` off-host (object storage) + weekly restore drill to scratch DB; retain ≥7d.
- **Logs:** json-file rotation (10MB×3); Sentry for exceptions; worker heartbeat alert if stale >2min.
- **Update/rollback:** redeploy previous image tag; migrations must be backward-compatible one release.
- **HTTPS:** proxy auto-cert (Let's Encrypt) or owned cert; HSTS; dashboard behind auth always.

## 4. Pre-live gate (Phase 8)
Paper mode ≥ agreed period (DECISIONS) with latency/delivery/outcome log reviewed → only then owner may approve `approved_for_alerting` strategies. No auto-execution at any stage.
