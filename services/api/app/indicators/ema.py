"""Deterministic exponential moving average (PLAN.md §6 unit-tested indicators).

Formula (documented in docs/strategies/EMA_15_50_CROSSOVER_1M.md):

    alpha  = 2 / (period + 1)
    ema[0] = closes[0]                                  (series seed)
    ema[t] = alpha * closes[t] + (1 - alpha) * ema[t-1]

This is identical to pandas ``Series.ewm(span=period, adjust=False).mean()``.
It is a pure function of the series passed in: the caller controls the window,
so live evaluation and backtesting produce identical values for identical
inputs (see StrategyBox window rules).
"""
from __future__ import annotations

from collections.abc import Sequence


def ema(closes: Sequence[float], period: int) -> list[float]:
    """Return the EMA series for ``closes``; output length == input length."""
    if period < 1:
        raise ValueError("period must be >= 1")
    if not closes:
        return []
    alpha = 2.0 / (period + 1.0)
    out = [float(closes[0])]
    prev = out[0]
    for close in closes[1:]:
        prev = alpha * float(close) + (1.0 - alpha) * prev
        out.append(prev)
    return out
