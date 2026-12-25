# Development Plan — Trading Signal Intelligence App

> **Source:** `PLAN.md` §14, §17 · Estimates are planning ranges, not guarantees. **Gate: present this pack + §18 decisions for owner approval before Phase 1 coding.** Work phase-at-a-time; each phase ends with report: work done, files changed, tests run + results, known limitations (§17.16).

| Phase | Scope | Deliverable | Est. |
|---|---|---|---|
| **0** Product & strategy spec | Confirm provider, market, instruments, timeframes; write strategy rules/research brief; define expiry+outcome; confirm Telegram destination | Approved MVP spec + strategy research brief | 2–4d |
| **1** Foundation | Repo structure (§16), Next.js + FastAPI, Postgres+migrations, Redis+worker, auth, env config, dashboard shell, `/api/health` | Running foundation | 3–5d |
| **2** Market data | First **official** adapter, historical fetch, live subscribe/polling, normalizer, ts/completeness/dedup validation, feed health | Reliable normalized feed | 3–6d |
| **3** Strategy & backtest | Indicator library, strategy interface, one documented strategy, unit tests, backtest + out-of-sample + look-ahead checks, metrics | Reproducible test results (approval ≠ coded) | 5–10d+ |
| **4** Signal lifecycle | Candidates, validator + reason codes, dedup/idempotency, version snapshots, expiry/outcome, history | Auditable signal engine | 3–5d |
| **5** Telegram | Bot config (secrets), test flow, templates, retries, delivery logs, dup/failure tests | Reliable Telegram alerts | 1–3d |
| **6** Dashboard & analytics | Overview/live/markets/strategies/history/analytics, monitoring controls, global pause/kill-switch | Usable dashboard | 3–6d |
| **7** SMS | Verify provider docs/pricing/sender-ID, adapter, opt-in, test flow, delivery status | Optional SMS | 1–3d |
| **8** Deploy & paper trade | Docker deploy, HTTPS, backups, health/monitoring; continuous paper mode; measure latency/reliability; fix ops issues | Deployed monitored paper system + ops report | 5–14d → ongoing |

## Ordered task backlog (next phase)

**Phase 0 (do first):** D-01…D-10 in [DECISIONS.md](DECISIONS.md) → verify provider official API → fill [STRATEGY_SPEC_TEMPLATE.md](STRATEGY_SPEC_TEMPLATE.md) for candidate #1 → sign-off.
**Phase 1:** init monorepo per [ARCHITECTURE §6](ARCHITECTURE.md) · `docker-compose.yml` (postgres, redis) · Alembic baseline from [DATABASE.md](DATABASE.md) · FastAPI skeleton + `/health` · Next.js shell + auth stub · CI: lint+types+tests ([TESTING.md](TESTING.md)).
**Phase 2:** adapter per [PROVIDER_ADAPTER_SPEC.md](PROVIDER_ADAPTER_SPEC.md) + fixture tests · ingestion worker · staleness watchdog · Markets health UI hookup.
**Phase 3:** indicators (pure fns) → strategy impl behind interface → backtest runner (isolated state) → metrics incl. expectancy w/ stated payout.
**Phase 4:** validator/dedup/outcome workers per [SIGNAL_LIFECYCLE.md](SIGNAL_LIFECYCLE.md).
**Phase 5:** Telegram per [NOTIFICATION_SPEC.md](NOTIFICATION_SPEC.md).
**Phase 6:** pages per [PRD §5.1](PRD.md) + SSE stream.
**Phase 7–8:** SMS adapter; deploy per [DEPLOYMENT.md](DEPLOYMENT.md); paper-trading observation log.

## Working rules (PLAN §17)
Inspect repo & plan before editing · no invented endpoints · no scraping/private endpoints · no auto-execution ever · no hardcoded strategy pre-approval · no profitability claims from small/in-sample tests · tests+lint+types per module · docs + `.env.example` updated with config changes · migrations for schema · UTC + provenance preserved.
