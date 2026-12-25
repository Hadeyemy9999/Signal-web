"""Strategy scanning engine shared by backtests and the live signal worker.

The engine feeds a strategy a sliding window of the most recent completed
candles and records every candidate the strategy emits. It contains no
strategy-specific logic: new strategies work here automatically.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from app.market_data.models import Candle
from app.strategies.base import SignalCandidate, Strategy, StrategyContext
from app.strategies.errors import (
    InsufficientCandles,
    InvalidStrategyInput,
)


@dataclass(frozen=True)
class ScanResult:
    candidates: list[SignalCandidate]
    evaluations: int          # candles that were fully evaluated
    skipped_invalid: int      # windows rejected by data-integrity guards


def evaluate_latest(
    strategy: Strategy,
    *,
    instrument: str,
    timeframe: str,
    candles: Sequence[Candle],
) -> SignalCandidate | None:
    """Evaluate only the most recent candle (the live path).

    The caller passes recent completed candles (at least ``window_size``);
    the strategy itself slices its fixed window, so the live worker can hand
    over whatever history it fetched.
    """
    ctx = StrategyContext(instrument=instrument, timeframe=timeframe, candles=candles)
    return strategy.evaluate(ctx)


def scan(
    strategy: Strategy,
    *,
    instrument: str,
    timeframe: str,
    candles: Sequence[Candle],
    on_invalid: str = "skip",
) -> ScanResult:
    """Evaluate every candle and collect candidates (the backtest path).

    For each candle ``i`` the strategy sees exactly ``window_size`` candles
    ending at ``i`` — identical to the window the live path passes — so a
    backtest and live monitoring produce the same signal for the same data.

    Windows that violate data-integrity rules (gaps, incomplete candles,
    too little history) are counted in ``skipped_invalid`` and produce no
    signal, mirroring the live data-quality lockout. With
    ``on_invalid="raise"`` the first invalid full window raises instead.
    """
    if on_invalid not in ("skip", "raise"):
        raise ValueError("on_invalid must be 'skip' or 'raise'")
    if not isinstance(strategy, Strategy):
        raise TypeError("strategy must be a Strategy instance")

    window = strategy.window_size
    ordered = list(candles)
    candidates: list[SignalCandidate] = []
    evaluations = 0
    skipped = 0

    for index in range(len(ordered)):
        chunk = ordered[max(0, index - window + 1): index + 1]
        if len(chunk) < window:
            continue  # still warming up
        ctx = StrategyContext(instrument=instrument, timeframe=timeframe, candles=chunk)
        try:
            candidate = strategy.evaluate(ctx)
        except InsufficientCandles:
            skipped += 1
            continue
        except InvalidStrategyInput:
            if on_invalid == "raise":
                raise
            skipped += 1
            continue
        evaluations += 1
        if candidate is not None:
            candidates.append(candidate)

    return ScanResult(candidates=candidates, evaluations=evaluations, skipped_invalid=skipped)
