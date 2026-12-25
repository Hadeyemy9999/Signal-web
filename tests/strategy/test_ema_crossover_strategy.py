"""Rule-boundary tests for the EMA 15/50 crossover strategy (docs/strategies)."""
from __future__ import annotations

import json
import random
import unittest
from datetime import timedelta

from support import BASE_TIME, FLAT, PREFIX, make_candles

from app.strategies.base import Direction, StrategyContext
from app.strategies.engine import evaluate_latest, scan
from app.strategies.errors import (
    InsufficientCandles,
    InvalidStrategyInput,
    InvalidStrategyParams,
    StrategyNotApplicable,
)
from app.strategies.implementations.ema_15_50_crossover import EmaCrossoverStrategy


def strategy(**overrides) -> EmaCrossoverStrategy:
    return EmaCrossoverStrategy(**overrides)


def context(candles, *, instrument="EURUSD", timeframe="1m"):
    return StrategyContext(instrument=instrument, timeframe=timeframe, candles=candles)


class EmaCrossoverRules(unittest.TestCase):
    def test_defaults_match_the_approved_spec(self) -> None:
        s = strategy()
        self.assertEqual(s.strategy_id, "ema_15_50_crossover")
        self.assertEqual(s.version, "1.0.0")
        self.assertEqual(s.supported_timeframes, ("1m",))
        self.assertEqual(
            dict(s.default_params),
            {
                "fast_period": 15,
                "slow_period": 50,
                "lookback_candles": 500,
                "expiry_minutes": 15,
            },
        )
        self.assertEqual(s.window_size, 500)

    def test_flat_market_produces_no_signal(self) -> None:
        candles = make_candles([FLAT] * 500)
        self.assertIsNone(strategy().evaluate(context(candles)))

    def test_cross_above_emits_call_on_the_crossing_candle(self) -> None:
        candles = make_candles(PREFIX + [100.5])
        candidate = strategy().evaluate(context(candles))
        self.assertIsNotNone(candidate)
        assert candidate is not None
        self.assertEqual(candidate.direction, Direction.CALL)
        self.assertEqual(candidate.candle_open_time, BASE_TIME + timedelta(minutes=499))
        self.assertEqual(candidate.generated_at, BASE_TIME + timedelta(minutes=500))
        self.assertEqual(candidate.reference_price, 100.5)
        self.assertEqual(candidate.expiry_minutes, 15)
        self.assertEqual(candidate.expiry_at, candidate.generated_at + timedelta(minutes=15))
        self.assertLessEqual(candidate.diagnostics["prev_diff"], 0.0)
        self.assertGreater(candidate.diagnostics["cur_diff"], 0.0)

    def test_cross_below_emits_put_on_the_crossing_candle(self) -> None:
        candles = make_candles(PREFIX + [99.5])
        candidate = strategy().evaluate(context(candles))
        self.assertIsNotNone(candidate)
        assert candidate is not None
        self.assertEqual(candidate.direction, Direction.PUT)
        self.assertEqual(candidate.reference_price, 99.5)
        self.assertGreaterEqual(candidate.diagnostics["prev_diff"], 0.0)
        self.assertLess(candidate.diagnostics["cur_diff"], 0.0)

    def test_crossover_gate_emits_once_per_crossing(self) -> None:
        s = strategy()
        closes = PREFIX + [100.5, 100.6, 100.7, 100.8]  # trend continues after the cross
        candles = make_candles(closes)
        for index in range(500, len(candles)):
            self.assertIsNone(
                s.evaluate(context(candles[index - 499: index + 1])),
                msg=f"no repeat signal expected at index {index}",
            )

    def test_call_then_put_when_trend_reverses(self) -> None:
        candles = make_candles(PREFIX + [100.5, 100.6, 99.0])
        result = scan(strategy(), instrument="EURUSD", timeframe="1m", candles=candles)
        self.assertEqual(
            [c.direction for c in result.candidates],
            [Direction.CALL, Direction.PUT],
        )
        self.assertEqual(result.evaluations, 3)
        self.assertEqual(result.skipped_invalid, 0)
        self.assertEqual(result.candidates[0].candle_open_time, BASE_TIME + timedelta(minutes=499))
        self.assertEqual(result.candidates[1].candle_open_time, BASE_TIME + timedelta(minutes=501))

    def test_strategy_is_deterministic(self) -> None:
        ctx = context(make_candles(PREFIX + [100.5]))
        first = strategy().evaluate(ctx)
        second = strategy().evaluate(ctx)
        self.assertEqual(first, second)

    def test_candidate_event_key_and_snapshot(self) -> None:
        candidate = strategy().evaluate(context(make_candles(PREFIX + [100.5])))
        assert candidate is not None
        self.assertEqual(
            candidate.event_key,
            "ema_15_50_crossover@1.0.0|EURUSD|1m|2026-01-05T08:19:00Z|CALL",
        )
        payload = json.loads(json.dumps(candidate.snapshot()))
        self.assertEqual(payload["direction"], "CALL")
        self.assertEqual(payload["params"]["fast_period"], 15)
        self.assertAlmostEqual(payload["diagnostics"]["ema_fast"], 100.0625, places=10)

    def test_matches_independent_sign_flip_oracle(self) -> None:
        # Fixed-window oracle: recompute EMA(15)/EMA(50) on every 500-candle
        # window and flag sign changes of the spread.
        from app.indicators.ema import ema

        rng = random.Random(20260105)
        closes = [100.0]
        for _ in range(1199):
            closes.append(round(closes[-1] + rng.choice([-0.08, -0.04, 0.04, 0.08]), 4))
        candles = make_candles(closes)

        expected: list[tuple[str, int]] = []
        for i in range(499, len(closes)):
            window = closes[i - 499: i + 1]
            fast = ema(window, 15)
            slow = ema(window, 50)
            prev_diff = fast[-2] - slow[-2]
            cur_diff = fast[-1] - slow[-1]
            if prev_diff <= 0 < cur_diff:
                expected.append(("CALL", i))
            elif prev_diff >= 0 > cur_diff:
                expected.append(("PUT", i))

        result = scan(strategy(), instrument="EURUSD", timeframe="1m", candles=candles)
        expected_signals = [(direction, candles[i].open_time) for direction, i in expected]
        actual_signals = [(c.direction.value, c.candle_open_time) for c in result.candidates]
        self.assertEqual(actual_signals, expected_signals)
        self.assertGreater(len(expected), 0, "random walk should contain crossovers")

    def test_older_history_does_not_change_the_signal(self) -> None:
        # 700 extra candles before the crossing must not affect the signal on
        # the final candle: the strategy always evaluates the last 500 candles.
        closes = [95.0] * 300 + [100.0] * 400 + PREFIX + [100.5]
        candles = make_candles(closes)
        scanned = scan(strategy(), instrument="EURUSD", timeframe="1m", candles=candles)
        on_last_candle = [
            c for c in scanned.candidates if c.candle_open_time == candles[-1].open_time
        ]
        self.assertEqual(len(on_last_candle), 1)
        live = evaluate_latest(
            strategy(), instrument="EURUSD", timeframe="1m", candles=candles[-500:]
        )
        self.assertEqual(on_last_candle[0], live)
        self.assertEqual(live.direction, Direction.CALL)

    def test_extra_older_candles_in_context_are_ignored(self) -> None:
        base = make_candles(PREFIX + [100.5])
        older = make_candles(
            [94.0] * 25, start=BASE_TIME - timedelta(minutes=25)
        )
        longer = older + base  # same last 500 candles plus 25 older ones
        s = strategy()
        from_base = s.evaluate(context(base))
        from_longer = s.evaluate(context(longer))
        assert from_base is not None and from_longer is not None
        self.assertEqual(from_base.direction, from_longer.direction)
        self.assertEqual(from_base.reference_price, from_longer.reference_price)
        self.assertEqual(from_base.diagnostics, from_longer.diagnostics)


class EmaCrossoverDataGuards(unittest.TestCase):
    def test_insufficient_candles(self) -> None:
        with self.assertRaises(InsufficientCandles):
            strategy().evaluate(context(make_candles([FLAT] * 499)))

    def test_incomplete_candle_is_rejected(self) -> None:
        candles = make_candles([FLAT] * 500, incomplete={499})
        with self.assertRaises(InvalidStrategyInput):
            strategy().evaluate(context(candles))

    def test_gap_in_window_is_rejected(self) -> None:
        candles = make_candles([FLAT] * 500, gap_after={497})
        with self.assertRaises(InvalidStrategyInput):
            strategy().evaluate(context(candles))

    def test_out_of_order_candles_are_rejected(self) -> None:
        candles = make_candles([FLAT] * 500)
        candles[10], candles[11] = candles[11], candles[10]
        with self.assertRaises(InvalidStrategyInput):
            strategy().evaluate(context(candles))

    def test_instrument_mismatch_is_rejected(self) -> None:
        with self.assertRaises(InvalidStrategyInput):
            strategy().evaluate(context(make_candles([FLAT] * 500), instrument="GBPUSD"))

    def test_unsupported_timeframe(self) -> None:
        candles = make_candles([FLAT] * 500, timeframe="5m", step=timedelta(minutes=5))
        with self.assertRaises(StrategyNotApplicable):
            strategy().evaluate(context(candles, timeframe="5m"))


class EmaCrossoverParams(unittest.TestCase):
    def test_fast_must_be_below_slow(self) -> None:
        with self.assertRaises(InvalidStrategyParams):
            strategy(fast_period=50, slow_period=50)

    def test_out_of_range_values_rejected(self) -> None:
        for bad in (
            {"fast_period": 1},
            {"slow_period": 1000},
            {"lookback_candles": 199},
            {"expiry_minutes": 0},
            {"expiry_minutes": 61},
        ):
            with self.subTest(bad=bad), self.assertRaises(InvalidStrategyParams):
                strategy(**bad)

    def test_lookback_must_be_at_least_twice_the_slow_period(self) -> None:
        with self.assertRaises(InvalidStrategyParams):
            strategy(slow_period=200, lookback_candles=300)

    def test_valid_override_is_usable(self) -> None:
        s = strategy(fast_period=9, slow_period=21, lookback_candles=200, expiry_minutes=10)
        self.assertEqual(s.window_size, 200)
        candles = make_candles([FLAT] * 199 + [100.5])
        candidate = s.evaluate(context(candles))
        assert candidate is not None
        self.assertEqual(candidate.params["fast_period"], 9)
        self.assertEqual(candidate.expiry_minutes, 10)


class EngineTests(unittest.TestCase):
    def test_scan_skips_warmup_and_invalid_windows(self) -> None:
        s = strategy()
        short = scan(s, instrument="EURUSD", timeframe="1m",
                     candles=make_candles([FLAT] * 120))
        self.assertEqual(short.candidates, [])
        self.assertEqual(short.evaluations, 0)
        self.assertEqual(short.skipped_invalid, 0)

        gapped = scan(s, instrument="EURUSD", timeframe="1m",
                      candles=make_candles([FLAT] * 500, gap_after={497}))
        self.assertEqual(gapped.candidates, [])
        self.assertEqual(gapped.evaluations, 0)
        self.assertEqual(gapped.skipped_invalid, 1)

    def test_scan_can_fail_loudly_on_invalid_windows(self) -> None:
        with self.assertRaises(InvalidStrategyInput):
            scan(
                strategy(),
                instrument="EURUSD",
                timeframe="1m",
                candles=make_candles([FLAT] * 500, gap_after={497}),
                on_invalid="raise",
            )


if __name__ == "__main__":
    unittest.main()
