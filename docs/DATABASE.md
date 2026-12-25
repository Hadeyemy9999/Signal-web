# Database Specification — Trading Signal Intelligence App

> **Source:** `PLAN.md` §8 · PostgreSQL · all timestamps `timestamptz` UTC · stable UUID PKs · Alembic (or equivalent) migrations — no unmanaged schema changes.

## 1. Entities

| Table | Purpose / key fields |
|---|---|
| `users` | id, email, timezone (display), preferences JSONB, created_at |
| `providers` | id, name, type, config_ref (secret-ref name only), enabled, created_at |
| `instruments` | id, provider_id FK, symbol, provider_symbol, market_category, display_name |
| `timeframes` | id/code (`1m`,`5m`,…), seconds, display_label |
| `candles` | provider_id, instrument_id, timeframe_code, ts/open_time, OHLC, volume NULL, is_complete, ingested_at |
| `strategies` | id, name, description, hypothesis, status, created_at |
| `strategy_versions` | strategy_id, version (semver/string), params JSONB, spec_ref/rules JSONB, supported_instruments/timeframes, status, approved_at |
| `monitoring_sessions` | id, started_at, ended_at, status, selected instrument ids (join or JSONB snapshot), config snapshot |
| `signals` | id, strategy_version_id, instrument_id, timeframe, direction `CALL|PUT`, generated_at, reference_price, expiry_at/horizon, status, idempotency_key UNIQUE, params_snapshot JSONB, provider_id |
| `signal_events` | id, signal_id FK, event_type, reason_code, detail JSONB, created_at — **append-only** |
| `signal_results` | signal_id UK FK, entry_price, evaluation_price, evaluated_at, outcome `win|loss|neutral|unresolved|void`, method, payout_assumption |
| `notification_channels` | id, type `telegram|sms`, destination_ref (chat ref / masked phone ref), enabled |
| `notification_attempts` | id, signal_id, channel_id, attempt_no, status, provider_message_id, error, attempted_at |
| `backtest_runs` | id, strategy_version_id, dataset_ref, period_start/end, params snapshot, status, created_at |
| `backtest_metrics` | run_id UK, n, wins/losses/neutrals, win_rate, expectancy, max_loss_streak, by-instrument breakdown JSONB |
| `audit_logs` | id, actor, action, entity, detail JSONB (redacted), created_at — append-only |
| `system_state` | singleton: global_pause, kill_switch, health, quiet_hours JSONB, updated_at |

## 2. Constraints & indexes

- **Candles:** `UNIQUE(provider_id, instrument_id, timeframe_code, ts)`; index `(instrument_id, timeframe_code, ts DESC)`. *(Partition by month once volume warrants; retention policy required before tick storage.)*
- **Signals:** `UNIQUE(idempotency_key)` where key = `hash(provider|instrument|strategy_version|timeframe|candle_ts|direction)`; indexes on `generated_at DESC`, `(instrument_id, generated_at)`, `(strategy_version_id, status)`.
- **Events/attempts/audit:** FK cascade-restrict; never UPDATE/DELETE lifecycle/audit rows (corrections = new event).
- **Enums:** use CHECK constraints or PG enums: signal status & outcome & strategy status per [SIGNAL_LIFECYCLE.md](SIGNAL_LIFECYCLE.md).

## 3. Rules (PLAN §8)

Timezone-aware UTC everywhere; snapshot strategy version+params onto every signal (survives later edits); **no secrets in DB columns** — store secret *references* (`config_ref`, `destination_ref`), values live in env/secrets manager ([SECURITY.md](SECURITY.md)) and phone numbers masked; retention/cleanup defined before high-volume ingestion; raw provider payloads in separate optional `raw_payloads` (JSONB, TTL) only if permitted — MVP default: normalized candles + diagnostics.

## 4. Migrations & ops

Alembic revisions per change, reversible where feasible; seed `timeframes` reference rows; backup via PITR/`pg_dump` schedule with **restore tested** ([DEPLOYMENT.md](DEPLOYMENT.md)); least-privilege DB user; connection pooling via SQLAlchemy/asyncpg.
