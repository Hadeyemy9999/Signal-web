"""Canonical market-data models shared by every strategy (PLAN.md §7.5).

Provider-agnostic: adapters normalise their payloads into these types.
All timestamps are timezone-aware UTC; all candles are closed candles.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum

# Timeframe code -> duration. Extend here when new timeframes are enabled.
TIMEFRAME_SECONDS: dict[str, int] = {
    "1m": 60,
    "5m": 300,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "4h": 14400,
    "1d": 86400,
}


def timeframe_delta(code: str) -> timedelta:
    """Return the duration of a timeframe code, raising KeyError if unknown."""
    if code not in TIMEFRAME_SECONDS:
        raise KeyError(f"unsupported timeframe: {code!r}")
    return timedelta(seconds=TIMEFRAME_SECONDS[code])


class MarketCategory(str, Enum):
    FOREX = "forex"
    METALS = "metals"
    CRYPTO = "crypto"
    SYNTHETIC = "synthetic_indices"
    STOCKS = "stocks"
    COMMODITIES = "commodities"


@dataclass(frozen=True, slots=True)
class Candle:
    """One normalised, closed candle.

    ``open_time`` is the candle's opening instant in UTC (e.g. a 1m candle
    opening at 10:35:00Z covers 10:35:00Z–10:36:00Z and closes at 10:36:00Z).
    """

    instrument: str
    timeframe: str
    open_time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float | None = None
    is_complete: bool = True
    provider: str = ""

    @property
    def duration(self) -> timedelta:
        return timeframe_delta(self.timeframe)

    @property
    def close_time(self) -> datetime:
        return self.open_time + self.duration

    def __post_init__(self) -> None:
        if self.open_time.tzinfo is None or self.open_time.utcoffset() != timedelta(0):
            raise ValueError("open_time must be timezone-aware UTC")
        if self.timeframe not in TIMEFRAME_SECONDS:
            raise ValueError(f"unsupported timeframe: {self.timeframe!r}")
        if self.high < max(self.open, self.close) or self.low > min(self.open, self.close):
            raise ValueError("candle OHLC is inconsistent")
        if self.low > self.high:
            raise ValueError("candle low is above high")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
