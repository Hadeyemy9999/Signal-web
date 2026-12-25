"""Unit tests for the canonical candle model."""
from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone

from support import BASE_TIME

from app.market_data.models import Candle, timeframe_delta


def candle(**overrides):
    values = dict(
        instrument="EURUSD",
        timeframe="1m",
        open_time=BASE_TIME,
        open=1.1000,
        high=1.1020,
        low=1.0990,
        close=1.1015,
    )
    values.update(overrides)
    return Candle(**values)


class CandleModelTests(unittest.TestCase):
    def test_close_time_is_open_plus_timeframe(self) -> None:
        self.assertEqual(candle().close_time, BASE_TIME + timedelta(minutes=1))

    def test_naive_timestamp_rejected(self) -> None:
        with self.assertRaises(ValueError):
            candle(open_time=datetime(2026, 1, 5, 0, 0))

    def test_non_utc_offset_rejected(self) -> None:
        lagos = timezone(timedelta(hours=1))
        with self.assertRaises(ValueError):
            candle(open_time=datetime(2026, 1, 5, 0, 0, tzinfo=lagos))

    def test_unknown_timeframe_rejected(self) -> None:
        with self.assertRaises(ValueError):
            candle(timeframe="7m")

    def test_inconsistent_ohlc_rejected(self) -> None:
        with self.assertRaises(ValueError):
            candle(high=1.1005, close=1.1015)  # close above high
        with self.assertRaises(ValueError):
            candle(low=1.1030, high=1.1020)  # low above high

    def test_timeframe_delta(self) -> None:
        self.assertEqual(timeframe_delta("1m"), timedelta(minutes=1))
        self.assertEqual(timeframe_delta("5m"), timedelta(minutes=5))
        with self.assertRaises(KeyError):
            timeframe_delta("7m")


if __name__ == "__main__":
    unittest.main()
