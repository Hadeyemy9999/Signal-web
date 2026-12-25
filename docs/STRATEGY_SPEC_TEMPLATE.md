# Strategy Specification Template — Trading Signal Intelligence App

> **Source:** `PLAN.md` §5.3, §6 · Copy per strategy version; **no rule is coded before owner approval** (§17.8). A strategy is *not* approved merely because it is coded.

## 1. Identity
- Strategy ID / name / **version** (semver):
- Status: `draft` (→ testing → paper → approved_for_alerting → disabled → archived):
- Hypothesis (one paragraph, falsifiable):
- Owner / approver + date:

## 2. Applicability
- Market category(ies) / instrument(s):
- Timeframe(s):
- Sessions / hours excluded:
- Data requirements (candles needed, `is_complete` only?, intrabar permitted? Y/N — default N):

## 3. Indicators (exact formulas)
| Indicator | Formula / library fn | Params | Warm-up candles |
|---|---|---|---|
| e.g. EMA | `ewm(span=n, adjust=False)` | n ∈ […] | n |

## 4. Rules (measurable only — "strong trend" forbidden unless quantified)
- **CALL/UP if** (conjunction of conditions on completed candle *t*):
- **PUT/DOWN if**:
- **Confirmation** (if any):
- **No-trade if** (filters: volatility band, spread/session, news blackout…):
- Signal timestamp convention: candle *open* / *close* time (state one):
- Entry/reference price: close of *t* / next open / …:
- Expiry / evaluation horizon: ___ minutes (binary-style) or ___ candles:
- Cooldown / max signals per instrument per hour:
- Direction mapping edge cases (equal values ⇒ neutral/no signal):

## 5. Parameters (allowed ranges + defaults)
| Param | Type | Min | Max | Default | Rationale |
|---|---|---|---|---|---|

## 6. Assumptions & limitations
- Payout ratio `r` used for expectancy (if any): ___ ⇒ break-even `1/(1+r)` = ___ (reference only)
- Known failure conditions / limitations:
- Execution differences vs signal source (spread, latency, feed ≠ broker price):

## 7. Validation evidence (links to results)
- Unit tests (indicator + every rule boundary): ☐
- Backtest: period, n, win/loss/neutral, expectancy, max losing streak, by instrument/timeframe/session — recorded in `backtest_runs`:
- Look-ahead check: ☐ · Out-of-sample: ☐ · Walk-forward: ☐ · Paper period: ___ signals, ___ days:
- Approval decision + date (owner): ☐ approved_for_alerting

## Candidate families to research (PLAN §6 — hypotheses, not proven)
1. Trend-following 2. Momentum (RSI + confirmation) 3. Price action (S/R, breakout, retest). Pick per [DECISIONS.md](DECISIONS.md) D-06.
