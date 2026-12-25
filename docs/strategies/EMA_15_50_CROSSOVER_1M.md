# Strategy Specification — 15/50 EMA Crossover (1m)

> Filled from [STRATEGY_SPEC_TEMPLATE.md](../STRATEGY_SPEC_TEMPLATE.md). Rules supplied by the product owner (DECISIONS D-06). **Implementation:** `ema_15_50_crossover@1.0.0` in `services/api/app/strategies/implementations/ema_15_50_crossover.py`. **Stage: `testing`** — unit tests pass, historical backtest and paper-trading evidence are still required before `approved_for_alerting` (PLAN §6, §14 Phase 3).

## 1. Identity
- Strategy ID: `ema_15_50_crossover` · **Version:** 1.0.0 (semver; bump on any rule/default change)
- Status: `testing`
- Hypothesis: A fast EMA crossing a slow EMA on the closed 1-minute candle marks the instant momentum flips against the prior trend; the first 15 minutes after the cross should favour the cross direction more often than not.
- Owner approval of rules: given (chat, "15 EMA × 50 EMA Crossover Strategy"). Formal approval for alerting: ☐ pending evidence below.

## 2. Applicability
- Market category: forex majors, metals, crypto (owner-selected instruments — D-03): EUR/USD, USD/JPY, USD/CAD, GBP/USD, XAU/USD, XAG/USD, BTC/USD, ETH/USD.
- Timeframe: **1m only** (other timeframes are rejected with `StrategyNotApplicable`).
- Sessions: none excluded in v1 (see limitations: weekend feed gaps).
- Data requirements: closed candles only (`is_complete = true`); **intrabar evaluation not permitted**; contiguous 1m timestamps (gaps rejected).

## 3. Indicators
| Indicator | Formula | Params | Warm-up |
|---|---|---|---|
| EMA fast | `alpha = 2/(n+1); ema[0]=close[0]; ema[t]=alpha*close[t]+(1-alpha)*ema[t-1]` (`app/indicators/ema.py`, equals `pandas ewm(span=n, adjust=False)`) | `fast_period = 15` | 2 EMA values in window |
| EMA slow | same | `slow_period = 50` | 2 EMA values in window |

**Evaluation window (fixed):** the EMA pair is always computed over the most recent **500 closed candles** (`lookback_candles`). This makes live and backtest identical for identical data: the seed's residual weight on EMA(50) at 500 bars is ≈ 4×10⁻⁵.

## 4. Rules (evaluated on the last closed candle *t* of a contiguous window)
- **CALL / UP** iff `EMA15[t-1] ≤ EMA50[t-1]` **and** `EMA15[t] > EMA50[t]`.
- **PUT / DOWN** iff `EMA15[t-1] ≥ EMA50[t-1]` **and** `EMA15[t] < EMA50[t]`.
- **Crossover gate (once per crossing):** a signal is emitted only on the candle where the spread changes sign. While the sign is unchanged no signal is produced; the strategy holds no memory, so re-evaluation of the same candle yields the same candidate (dedup then happens on the signal's idempotency key).
- Flat market (spread exactly 0 and unchanged): no signal.
- **Signal timestamp convention:** `candle_open_time` = open time of candle *t*; **`generated_at` = close time of candle *t*** (= `candle_open_time + 1 min`, UTC).
- **Reference price:** `close` of candle *t*.
- **Expiry / evaluation horizon:** 15 minutes ⇒ `expiry_at = generated_at + 15 min`.
- **Cooldown / max frequency:** declared 0 minutes — the crossover gate itself limits output to one signal per crossing per instrument; the signal validator still enforces declared limits and duplicate keys.

## 5. Parameters
| Param | Type | Min | Max | Default | Rationale |
|---|---|---|---|---|---|
| `fast_period` | int | 2 | 100 | 15 | owner rule |
| `slow_period` | int | 3 | 400 | 50 | owner rule; must exceed `fast_period` |
| `lookback_candles` | int | 200 | 5000 | 500 | fixed evaluation window; must be ≥ 2×`slow_period` for a stable EMA seed |
| `expiry_minutes` | int | 1 | 60 | 15 | owner rule (trade duration) |

Any change to a default value is a **new strategy version** and requires fresh evidence.

## 6. Assumptions, outcome conventions & limitations
- **Outcome method (needs owner confirmation, D-10):** at `expiry_at`, compare the evaluation candle's close (the 1m candle that closes at `expiry_at`) with `reference_price`: close above ⇒ CALL wins / PUT loses; below ⇒ opposite; equal ⇒ `neutral`. Evaluate from the same data source used to generate the signal; gaps at expiry ⇒ `unresolved`.
- **Payout (optional, configurable, not hard-coded):** break-even win rate = `1/(1+r)`; at `r = 0.80` ⇒ 55.56%. Not a claim about this strategy.
- **Feed gaps:** a missing/incomplete candle invalidates the window; the strategy refuses to evaluate (`InvalidStrategyInput`) and live monitoring must lock out until 500 contiguous closed candles exist again. For 24/5 instruments this means signals pause after weekends/holidays/outages until the window refills (≈ 8h20m on 1m).
- **Known failure conditions:** low-liquidity/choppy sessions where EMA15 and EMA50 interleave (whipsaw clusters of alternating signals); news spikes that cross and reverse within the 15-minute horizon; latency between candle close and alert delivery (an alert that arrives late is non-actionable).
- Spread/costs and the difference between the signal feed and the user's executing platform are outside this strategy.

## 7. Validation evidence
- Unit tests (46 passing — `tests/strategy/`): EMA formula vs hand-computed values; CALL/PUT on exact crossing candles; once-per-crossing gate; CALL→PUT reversal; flat market; boundary equality (`prev_diff == 0`); determinism; fixed-window invariance to older history; oracle check of 1200-candle random walk; data guards (incomplete, gap, out-of-order, wrong instrument/timeframe, short window); parameter bounds; StrategyBox registry behaviour. ☑
- Historical backtest (real 1m data, n, win/loss/neutral, expectancy, max losing streak, per instrument): ☐ pending data provider (D-02)
- Look-ahead check ☐ · Out-of-sample ☐ · Walk-forward ☐ · Paper trading ☐
