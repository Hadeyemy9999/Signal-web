# Open Decisions Register — Trading Signal Intelligence App

> **Source:** `PLAN.md` §18 · **None of these may be guessed by the coding agent.** Each blocks the phases noted. Record answer + date + owner here, then remove the blocker.

| ID | Decision | Candidates / notes | Blocks | Status |
|---|---|---|---|---|
| D-01 | Long-term market priorities | Forex, synthetic indices, crypto, stocks, commodities — order? | Roadmap only | ☐ OPEN |
| D-02 | **Initial data provider/platform** | **OWNER DECISION (2026-12-25): Deriv public API** — free, official, no token for market data; 1m candles via `ticks_history` (granularity 60) + live tick/candle subscriptions. TradingView stays for the owner's chart viewing only (no official public API; display-only ToS). **Open sub-task for Phase 2 start:** confirm which of the 8 symbols (`frxEURUSD`, `frxUSDJPY`, `frxUSDCAD`, `frxGBPUSD`, `frxXAUUSD`, `frxXAGUSD`, `cryBTCUSD`, `cryETHUSD`) are active for the owner's region via `active_symbols` — sandbox could not reach Deriv's WS endpoint | Phase 2 | ✔ ANSWERED |
| D-03 | **Initial market category + instrument(s)** | **ANSWERED (owner):** EUR/USD, USD/JPY, USD/CAD, GBP/USD, XAU/USD, XAG/USD, BTC/USD, ETH/USD (forex majors + metals + crypto) | Phase 0/2 | ✔ ANSWERED |
| D-04 | Initial timeframe(s) | **ANSWERED (owner):** 1-minute (1m) primary; 5m not required for v1 | Phase 0/2/3 | ✔ ANSWERED |
| D-05 | Telegram destination | Private chat vs channel; BotFather bot creation by owner | Phase 5 | ☐ OPEN |
| D-06 | **First strategy** | **ANSWERED (owner):** "15 EMA × 50 EMA Crossover" on 1m close; CALL/UP when EMA15 crosses above EMA50, PUT/DOWN when below; one signal per crossover only; 15-minute duration. Awaiting owner confirmation of sub-details in D-10 (reference price, expiry boundary, neutral tolerance) | Phase 3 | ◐ PARTIAL |
| D-07 | User scope confirmation | Personal single-user MVP assumed — confirm | Phase 1 auth scope | ☐ OPEN |
| D-08 | Hosting + budget | Cloud VPS (size/provider) | Phase 8 | ☐ OPEN |
| D-09 | Display timezone | e.g. Africa/Lagos; storage stays UTC | Phase 6 | ☐ OPEN |
| D-10 | **Outcome/evaluation method per market** | Reference source, entry/eval price convention, neutral tolerance, horizon, payout `r` if binary-style. **Proposed defaults awaiting owner confirmation** (written into strategy spec v1.0.0): reference price = close of signal candle; expiry = candle close + 15 min; outcome vs eval candle close at expiry; equal ⇒ neutral; same source as signals; gaps ⇒ unresolved. Payout `r` still blank | Phase 3/4, analytics validity | ◐ PARTIAL |
| D-11 | Paper-trading duration before live alerts | e.g. ≥2 weeks + N signals — owner sets | Phase 8 gate | ☐ OPEN |
| D-12 | SMS provider + sender ID (later) | Termii candidate — verify docs/pricing/NG rules at Phase 7 | Phase 7 | ☐ DEFERRED |

**Approval gate:** Phases 1+ do not start until D-02…D-06 (minimum) are answered and this pack is owner-approved (`PLAN §17` First task).
