"""Shared helpers for strategy tests (no external test dependencies)."""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Make ``app`` importable when tests are run from the repository root.
API_ROOT = Path(__file__).resolve().parents[2] / "services" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from app.market_data.models import Candle  # noqa: E402

BASE_TIME = datetime(2026, 1, 5, 0, 0, tzinfo=timezone.utc)  # a Monday, 00:00Z


def make_candles(
    closes: list[float],
    *,
    instrument: str = "EURUSD",
    timeframe: str = "1m",
    start: datetime = BASE_TIME,
    step: timedelta = timedelta(minutes=1),
    gap_after: set[int] | None = None,
    incomplete: set[int] | None = None,
) -> list[Candle]:
    """Build deterministic candles from a list of closes.

    Each candle opens at the previous close; ``gap_after`` inserts a skipped
    timestamp after the given index; ``incomplete`` marks a candle as open.
    """
    gap_after = gap_after or set()
    incomplete = incomplete or set()
    candles: list[Candle] = []
    t = start
    prev_close = closes[0]
    for index, close in enumerate(closes):
        high = max(prev_close, close) + 0.0005
        low = min(prev_close, close) - 0.0005
        candles.append(
            Candle(
                instrument=instrument,
                timeframe=timeframe,
                open_time=t,
                open=prev_close,
                high=high,
                low=low,
                close=close,
                is_complete=index not in incomplete,
                provider="test",
            )
        )
        prev_close = close
        t += step
        if index in gap_after:
            t += step
    return candles


FLAT = 100.0
PREFIX = [FLAT] * 499  # 499 flat candles; index 499 is the first movable one
