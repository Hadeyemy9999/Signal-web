# Notification Specification — Trading Signal Intelligence App

> **Source:** `PLAN.md` §5.5, §10 · Telegram first (MVP), SMS later, same interface, independently toggleable.

## 1. Channel interface
`send(signal_snapshot) → {provider_message_id}` / `test_message()` / `health()`. Implementations: Telegram (official Bot API), SMS (official API e.g. Termii — verify current docs, pricing, Nigerian sender-ID rules before building; Phase 7).

## 2. Message template (Telegram; SMS = first lines only, ≤ ~320 chars)

```
MARKET SIGNAL — CALL / UP
Instrument: EUR/USD        Market: Forex        Provider: [Provider]
Timeframe: 5 minutes
Generated: 2026-01-01T10:35:00Z (10:35:00 UTC)   Valid until: 10:40:00 UTC
Reference price: [Price]   Expiry/evaluation: 5 minutes
Strategy: Trend Momentum   Version: 1.0
Signal ID: [UUID]
Data status: Valid
Manual decision required. Informational signal — not a guarantee of outcome.
```
Rules: unique Signal ID, exact ts+tz, provider+instrument, valid-until; delayed/expired ⇒ prefix `⚠ EXPIRED — NOT ACTIONABLE`; never "guaranteed/certain/risk-free"; no account info or secrets; SMS never includes phone numbers in logs.

## 3. Delivery semantics
Queue (Redis/Celery) per channel; attempts recorded (`notification_attempts`: attempt_no, status, provider msg id, error, ts). Retry transient failures only (network/429/5xx): exponential backoff `1s→2s→4s→…` capped (e.g. 30s), max 5 attempts, ±jitter; **stop retrying once `now > valid_until`** ⇒ `notification_failed` (+ `EXPIRED_BEFORE_SEND` event). Idempotency: one successful delivery per `(signal,channel)` — retries check prior success first. Quiet hours & kill-switch suppress dispatch (recorded, not silent).

## 4. Config & secrets
Bot token / SMS key / destination (chat id, masked phone ref) via env/secrets only; `notification_channels` stores refs + `enabled`. Test endpoints: `POST /api/notifications/telegram/test`, `.../sms/test` (owner-auth). Destination is owner's private chat/channel only.

## 5. Acceptance
Test message delivered · valid signal sent exactly once per enabled channel · retry storm creates no duplicates · failures visible in dashboard + audit · secrets absent from logs (grep-tested).
