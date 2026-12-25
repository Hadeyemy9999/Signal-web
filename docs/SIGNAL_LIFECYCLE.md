# Signal Lifecycle Specification — Trading Signal Intelligence App

> **Source:** `PLAN.md` §4–5, §10–11 · Every signal traceable to strategy version, provider, timestamp, validation decisions.

## 1. State machine

```
candidate → validated → notified → expired → outcome_pending → win|loss|neutral|unresolved|void
    │            │           │
    ├─ rejected  ├─ notification_failed (retries exhausted; may re-enter notified on manual resend — new attempt rows)
    └─ cancelled (kill-switch / session stop before dispatch)
```
Terminal: `win/loss/neutral/unresolved/void/rejected/cancelled`. `notification_failed` is terminal-per-channel-attempt-series but signal record retained. **Never silently delete** rejected/failed signals; every transition appends `signal_events` row.

## 2. Candidate → validated (Validator checks, reason codes)

| Code | Condition (reject if…) |
|---|---|
| `INSUFFICIENT_DATA` | < required candles / warm-up incomplete |
| `STALE_DATA` | last candle older than provider/timeframe threshold |
| `MISALIGNED_TS` | candle open-time not aligned to timeframe grid (UTC) |
| `DATA_GAP` | missing candle in window / out-of-order / duplicate ts |
| `STRATEGY_NOT_APPROVED` | status ≠ enabled for current stage (`paper` ok in paper mode) |
| `DUPLICATE` | idempotency key exists (same instrument+version+timeframe+candle/event) |
| `EXPIRED_BEFORE_SEND` | expiry/valid-until already passed at dispatch |
| `SESSION_FILTER` | market/session/no-trade filter fails |
| `GLOBAL_PAUSE` | kill-switch / pause / quiet hours (quiet ⇒ hold-or-drop per setting, default drop+record) |
| `DATA_QUALITY_LOCKOUT` | feed unhealthy |

## 3. Identity & dedup
`signal.id` UUID; `idempotency_key = SHA256(provider|instrument|strategy_version|timeframe|candle_ts|direction)` — UNIQUE in DB. Notification idempotency: `(signal_id, channel_id)` UNIQUE on successful attempt; retries reuse attempt series, never double-send after success. Cooldown & max-frequency enforced in validator (strategy spec).

## 4. Reference price, expiry, outcome
Reference price = per strategy spec convention (default: close of signal candle). `expiry_at = generated_at + horizon`. Outcome evaluator (separate worker): at/after `expiry_at`, fetch reference-source price; `win` if direction correct, `loss` if opposite, `neutral` if equal (tick tolerance documented per market — DECISIONS D-10), `unresolved` if price unavailable after bounded retries, `void` if data invalid/gap. Store `entry_price, evaluation_price, evaluated_at, method, payout_assumption`. Signal results ≠ user account P&L.

## 5. Notification timing
Dispatch immediately on `validated`; suppress if `now > valid_until` (mark `EXPIRED_BEFORE_SEND`, event recorded). Late-delivered messages must be labelled non-actionable ([NOTIFICATION_SPEC.md](NOTIFICATION_SPEC.md)). See [RELIABILITY.md](RELIABILITY.md) for retries/backoff.
