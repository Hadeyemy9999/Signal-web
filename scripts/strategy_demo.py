#!/usr/bin/env python3
"""Quick demo: list the StrategyBox and scan synthetic 1m candles.

Run from the repo root:  python3 scripts/strategy_demo.py
Synthetic data only — this is not market data and not a trading signal.
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services" / "api"))

from app.market_data.models import Candle  # noqa: E402
from app.strategies import scan, strategy_box  # noqa: E402


def synth(closes: list[float]) -> list[Candle]:
    t = datetime(2026, 1, 5, 0, 0, tzinfo=timezone.utc)
    candles, prev = [], closes[0]
    for close in closes:
        candles.append(
            Candle(
                instrument="EURUSD",
                timeframe="1m",
                open_time=t,
                open=prev,
                high=max(prev, close) + 0.0005,
                low=min(prev, close) - 0.0005,
                close=close,
                provider="synthetic",
            )
        )
        prev, t = close, t + timedelta(minutes=1)
    return candles


def main() -> None:
    print("StrategyBox:")
    for entry in strategy_box.list():
        print(f"  - {entry['strategy_id']}@{entry['version']}  {entry['name']}  {entry['params']}")

    strategy = strategy_box.load("ema_15_50_crossover")
    closes = [100.0] * 499 + [100.5, 100.6, 99.0]
    result = scan(strategy, instrument="EURUSD", timeframe="1m", candles=synth(closes))
    print(f"\nevaluations={result.evaluations} skipped_invalid={result.skipped_invalid}")
    for c in result.candidates:
        print(
            f"  {c.direction.value}  candle={c.candle_open_time:%H:%M}Z  "
            f"generated={c.generated_at:%H:%M}Z  ref={c.reference_price}  "
            f"expires={c.expiry_at:%H:%M}Z  key={c.event_key}"
        )


if __name__ == "__main__":
    main()
