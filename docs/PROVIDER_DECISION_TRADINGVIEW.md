# Provider Decision Note — "TradingView for live market data"

> **Status:** decided — owner chose **Option A** on 2026-12-25, then selected **Deriv's public API** (free, official, no token needed for market data) as the data source; TradingView is for the owner's chart viewing only. First Phase 2 task: verify which of the 8 symbols are active for the owner's region. Checked 2026-12-25; not legal advice — the owner should read TradingView's current policies directly.

## 1. What the owner asked for
Use TradingView as the live market-data source for eight instruments (EUR/USD, USD/JPY, USD/CAD, GBP/USD, XAU/USD, XAG/USD, BTC/USD, ETH/USD) and evaluate the 15/50 EMA crossover in Python.

## 2. What is actually available (verified)
| Fact | Evidence |
|---|---|
| TradingView has **no official public market-data API** that lets an external app pull candles or price streams. Pine Script runs *inside* TradingView; nothing reads prices out of it except alert messages. | TradingView support docs; independent API overviews agree that the only programmatic export is alerts → webhooks |
| **Webhook alerts** are the single official bridge: an alert created on a chart (Pine Script or built-in) POSTs its *alert message* to a URL you host. Requires 2FA; available on paid plans. The payload contains only what the alert message says — no candle history. | https://www.tradingview.com/support/solutions/43000529348-how-to-configure-webhook-alerts/ |
| TradingView's Terms of Service license content **and market data, including alerts and webhooks,** for **display-only use**, and prohibit using them "for any form of automated trading, algorithmic decision-making, or any other non-display purposes". Redistribution is forbidden. | https://www.tradingview.com/policies/ (§3 "Ownership of information … redistribution of data; non-display usage") |
| Websites selling a "TradingView Data API" (e.g. tradingviewapi.com) are **third-party resellers**, explicitly "not affiliated with, endorsed by, or officially licensed by TradingView, Inc." They are not official and are not covered by TradingView's terms. | https://www.tradingviewapi.com/terms/ |
| TradingView's open-source **Lightweight Charts** library is unrelated to data supply — it only draws charts from data you already have. | PLAN §7.1 already lists it for our dashboard |

## 3. Why this conflicts with PLAN.md
PLAN §3 and §17.5–6 require an **official, documented, permitted** data API and forbid scraping/undocumented endpoints. PLAN §5.2, §5.6 and §6 require us to store normalised candles, detect stale/missing data, backtest in Python and evaluate outcomes from a reference source. TradingView webhooks provide none of that — and using TradingView data for automated decision-making is explicitly outside its display-only licence.

## 4. Options for the owner

| Option | What it means | Plan fit |
|---|---|---|
| **A — Official data provider (recommended)** | Pick a vendor/exchange with a documented REST/WebSocket API covering the four asset classes (forex majors, gold, silver, BTC, ETH). We build the adapter from [PROVIDER_ADAPTER_SPEC.md](PROVIDER_ADAPTER_SPEC.md); TradingView stays as the owner's chart-viewing tool and the dashboard uses Lightweight Charts with our provider data. | ✔ All plan principles kept. Needs one decision (which provider) + credentials. |
| **B — Hybrid: TradingView Pine alerts as trigger + official provider for candles** | A Pine Script indicator mirrors the EMA 15/50 rule on a 1m chart and POSTs one alert per bar close to our webhook receiver; the official provider supplies candles, validation, backtests and outcome evaluation. | ◐ Workable, but the strategy exists twice (Pine + Python) and must stay in sync; webhook delivery has no guarantee and can duplicate/delay; Pine alerts count as automated decision-making under the ToS — owner accepts that risk. |
| **C — TradingView webhooks only** | No candles in our app at all. | ✘ Cannot validate data, backtest, or compute outcomes. Not compatible with the plan. |

## 5. What we need from the owner
1. Choose A, B or C (A recommended).
2. If A or B: name a provider candidate (or ask for a comparison of official options covering all eight instruments). Verification of its API docs, rate limits, licensing and Nigerian availability then happens before any adapter code.
3. Until then, Phase 2 (market data) stays blocked. Everything data-independent (strategy engine, signal lifecycle, dashboard shell) can proceed.
