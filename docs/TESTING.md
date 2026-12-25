# Testing & Acceptance Specification — Trading Signal Intelligence App

> **Source:** `PLAN.md` §6, §15 · MVP is **not** done when UI loads or a Telegram message sends.

## 1. Test layers (repo `tests/`)
`unit/` indicators+normalizer+validator pure logic · `integration/` API+DB+Redis+workers (adapter fixtures, dedup, retry) · `strategy/` every rule boundary (equal values, warm-up edge, cooldown) · `backtesting/` reproducibility (same data+params ⇒ same signals), **look-ahead proof** (signal at *t* uses only ≤*t* data — truncate-future test). E2E (Playwright): start session → signal → Telegram-test-stub → history. CI gate: lint + type-check (mypy/tsc) + tests green before merge.

## 2. Strategy validation stages (PLAN §6)
Unit → historical backtest (correct tz data) → look-ahead checks → out-of-sample (reserved data) → walk-forward/rolling → paper trading → operational (latency, duplicates, missed). Record per run: sample size, win/loss/neutral, payout assumption, expectancy, max losing streak, breakdowns by instrument/timeframe/session. Optimising for win-rate alone is a defect; break-even `1/(1+r)` is reference math only.

## 3. Acceptance criteria (all must hold)
**Data:** documented/permitted adapter only · UTC aligned timestamps · stale/missing/dup/out-of-order detected · outage ⇒ health degraded/disconnected · no signals from invalid data.
**Strategy:** deterministic+documented · indicator unit tests · no look-ahead · version on every signal · assumptions+n visible · no unsupported profitability claim.
**Signal:** unique ID · dup conditions ⇒ one signal · ts/price/provider/version/expiry recorded · rejections carry reason codes · expired never shown actionable.
**Notification:** Telegram test works · exactly-once per channel · retries don't duplicate · failures visible+logged · no secrets in logs · SMS optional/independent.
**Operational:** runs with owner device offline · worker failure visible+recoverable · global pause stops generation · backup **restore tested** · dashboard shows last-data ts.

## 4. Key scenarios to script
Provider 429/outage mid-session · duplicate candle replay · clock skew · kill-switch during dispatch · Telegram 5xx×N then success · signal generated 1s before expiry · backtest on gapped data · quiet-hours suppression. Each asserts: correct reason code/health, audit/event rows, no duplicate notifications.
