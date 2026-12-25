# Product Requirements Document (PRD) — Trading Signal Intelligence App

> **Source plan:** `PLAN.md` (§1–5, §18–19) · **Status:** Draft — pending §18 decisions (see [Open Decisions](DECISIONS.md)) · **Scope:** MVP, personal use, signal-only

## 1. Purpose

Monitor selected markets, evaluate price data against deterministic configurable strategies, validate candidates, and alert the single owner via Telegram (SMS later). Record every signal and its observed outcome. **Never place trades, hold funds, or manage broker accounts.**

## 2. Users

| User | Description | Access |
|---|---|---|
| Owner-operator (sole MVP user) | Configures providers/strategies/notifications, starts/pauses monitoring, reviews signals & analytics, manually decides trades elsewhere | Full incl. admin/kill switch |

No public multi-tenancy at MVP (§1 Non-goals). Auth module still built (§12).

## 3. Goals / Non-Goals

**Goals:** unattended monitoring · permitted data ingest · deterministic reproducible rules · validated, deduplicated signals · Telegram delivery · traceable history · dashboard + health · paper outcome tracking · adapter-based expansion.

**Non-goals (MVP):** auto-execution, copy trading, custody, profitability claims, SaaS/multi-tenant, every broker/market, AI live decisions, scraping/undocumented endpoints.

## 4. Core workflow

Configure provider → select instruments → select strategy version + timeframe → start session → adapter ingests → normalizer → strategy engine (completed candles + explicitly permitted intrabar only) → validator → signal manager → notification queue → Telegram/SMS → outcome evaluator at expiry → dashboard/analytics. See [Signal Lifecycle](SIGNAL_LIFECYCLE.md).

## 5. Functional requirements

### 5.1 Dashboard pages
Overview (status, markets, recent signals, stats) · Live Signals (validation, timestamps, expiry, notification status) · Markets (provider, timeframe, last-ts, feed health) · Strategies (params, versions, enabled, test status) · Signal History (search/filter) · Analytics (counts, win/loss/neutral, payout-adjusted expectancy, by market/timeframe/strategy, loss-streak drawdown proxy) · Settings (provider, Telegram, SMS, preferences, timezone, system controls). Detail: [ARCHITECTURE §7](ARCHITECTURE.md).

### 5.2 Market monitoring
Multi-instrument model (MVP may enable one); configurable timeframes; connection state + last-success timestamp; detect stale/missing/duplicate/out-of-order candles & suspicious gaps; safe reconnect; rate-limit + backoff; store raw payloads only if useful & permitted, else normalized candles + diagnostics. Contract: [PROVIDER_ADAPTER_SPEC.md](PROVIDER_ADAPTER_SPEC.md).

### 5.3 Strategy configuration
Per strategy: id/name, version, description/hypothesis, supported categories/instruments/timeframes, required data/indicators, exact entry conditions, CALL/UP–PUT/DOWN mapping, expiry/horizon, confirms, no-trade filters, cooldown/max frequency, params + allowed ranges, status `draft→testing→paper→approved_for_alerting→disabled→archived`. No subjective rules ("strong trend") unless measured. Template: [STRATEGY_SPEC_TEMPLATE.md](STRATEGY_SPEC_TEMPLATE.md).

### 5.4 Signal validation (all must pass; failure ⇒ reason code)
Required candles/indicators present · fresh data · aligned tz-aware timestamps · strategy enabled & approved for current stage · not duplicate (instrument+strategy_version+timeframe+candle/event) · expiry still actionable · session/market filters pass · no global pause/data-quality lockout. Codes: [SIGNAL_LIFECYCLE.md](SIGNAL_LIFECYCLE.md).

### 5.5 Notifications
Telegram first (official Bot API, private chat/channel, secret token, test message, delivery log, bounded exponential retry, no duplicate sends). SMS later behind same interface (official API e.g. Termii — verify docs/pricing/sender-ID; never log phone numbers). Both independently toggleable. Spec: [NOTIFICATION_SPEC.md](NOTIFICATION_SPEC.md).

### 5.6 Outcome tracking
Method defined **before** reporting (per market/contract — open decision D-10); same/documented reference source; store entry/eval price + timestamps + horizon; outcomes `win|loss|neutral|unresolved|void`; signal performance ≠ user P&L; payout assumptions explicit & configurable (break-even `1/(1+r)` is a reference, not a claim).

## 6. Non-functional requirements

Fail safely (never fake "no signal" during outage) · UTC everywhere internally · traceability (strategy version, source, ts, validation decisions) · secrets never in code/logs · monitoring continues with owner device offline · mobile-usable dashboard. Detail: [SECURITY.md](SECURITY.md), [RELIABILITY.md](RELIABILITY.md).

## 7. MVP success (PLAN §19)

Reliable permitted feed for chosen initial market · data problems pause generation · one approved deterministic strategy · every candidate/accepted/rejected signal recorded with reasons · timely duplicate-free Telegram alerts · documented outcome method · health/history/paper stats visible · runs unattended on hosted server · no trade execution / no broker trading credentials.

## 8. Assumptions & open decisions

Provider, initial market/instrument(s), timeframe(s) (candidate 1m+5m), strategy, SMS timing, hosting/budget, display timezone, outcome method — **none guessed**; tracked in [DECISIONS.md](DECISIONS.md) with owners and unblocking criteria.
