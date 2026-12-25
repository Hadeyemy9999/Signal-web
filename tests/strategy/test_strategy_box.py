"""Tests for the StrategyBox registry and plug-in workflow."""
from __future__ import annotations

import unittest

from support import API_ROOT  # noqa: F401  (sets sys.path)

from app.strategies.base import SignalCandidate, Strategy, StrategyContext
from app.strategies.box import StrategyBox, strategy_box
from app.strategies.errors import InvalidStrategyParams, StrategyNotRegistered
from app.strategies.implementations.ema_15_50_crossover import EmaCrossoverStrategy


class DummyStrategy(Strategy):
    strategy_id = "dummy_always_flat"
    version = "0.1.0"
    name = "Dummy (test only)"
    description = "Test strategy that never signals."
    supported_timeframes = ("1m",)
    min_candles = 2
    default_params = {"threshold": 1}

    def __init__(self, threshold: int = 1) -> None:
        self.default_params = {"threshold": threshold}

    def evaluate(self, ctx: StrategyContext) -> SignalCandidate | None:
        return None


class StrategyBoxTests(unittest.TestCase):
    def test_default_box_lists_the_ema_strategy(self) -> None:
        listing = strategy_box.list()
        self.assertGreaterEqual(len(listing), 1)
        entry = next(e for e in listing if e["strategy_id"] == "ema_15_50_crossover")
        self.assertEqual(entry["version"], "1.0.0")
        self.assertEqual(entry["supported_timeframes"], ["1m"])
        self.assertEqual(entry["params"]["fast_period"], 15)
        self.assertEqual(entry["params"]["slow_period"], 50)

    def test_load_returns_shared_default_instance(self) -> None:
        first = strategy_box.load("ema_15_50_crossover")
        second = strategy_box.load("ema_15_50_crossover")
        self.assertIsInstance(first, EmaCrossoverStrategy)
        self.assertIs(first, second)

    def test_load_with_params_returns_configured_copy(self) -> None:
        default = strategy_box.load("ema_15_50_crossover")
        tuned = strategy_box.load("ema_15_50_crossover", params={"fast_period": 9})
        self.assertEqual(tuned.default_params["fast_period"], 9)
        self.assertEqual(tuned.default_params["slow_period"], 50)
        self.assertEqual(default.default_params["fast_period"], 15)
        self.assertIsNot(tuned, default)

    def test_load_with_invalid_params_is_rejected(self) -> None:
        with self.assertRaises(InvalidStrategyParams):
            strategy_box.load("ema_15_50_crossover", params={"fast_period": 80, "slow_period": 50})

    def test_unknown_strategy_or_version_raises(self) -> None:
        with self.assertRaises(StrategyNotRegistered):
            strategy_box.load("does_not_exist")
        with self.assertRaises(StrategyNotRegistered):
            strategy_box.load("ema_15_50_crossover", version="9.9.9")

    def test_new_strategy_plugs_in_without_touching_existing_code(self) -> None:
        box = StrategyBox()  # fresh box; discover() pulls in package implementations

        @box.register
        class Another(DummyStrategy):
            strategy_id = "another_one"

        loaded = box.load("another_one")  # immediately available, no discover() call
        self.assertEqual(loaded.default_params, {"threshold": 1})

        box.discover()  # idempotent; pulls the package's registered strategies
        ids = {e["strategy_id"] for e in box.list()}
        self.assertIn("ema_15_50_crossover", ids)
        self.assertIn("another_one", ids)
        self.assertEqual(len(box), len({(s.strategy_id, s.version) for s in box}))

    def test_duplicate_id_and_version_with_different_class_raises(self) -> None:
        box = StrategyBox()

        @box.register
        class First(DummyStrategy):
            strategy_id = "clash"

        with self.assertRaises(InvalidStrategyParams):
            @box.register
            class Second(DummyStrategy):
                strategy_id = "clash"

    def test_re_registering_same_class_is_allowed(self) -> None:
        box = StrategyBox()
        box.register(DummyStrategy)
        box.register(DummyStrategy)  # e.g. module reload
        self.assertIsInstance(box.load("dummy_always_flat"), DummyStrategy)

    def test_load_picks_highest_version_when_unspecified(self) -> None:
        box = StrategyBox()

        @box.register
        class V1(DummyStrategy):
            strategy_id = "versioned"
            version = "1.2.0"

        @box.register
        class V2(DummyStrategy):
            strategy_id = "versioned"
            version = "1.10.0"

        self.assertIs(type(box.load("versioned")), V2)
        self.assertIs(type(box.load("versioned", version="1.2.0")), V1)

    def test_window_size_defaults_to_min_candles(self) -> None:
        self.assertEqual(DummyStrategy().window_size, 2)


if __name__ == "__main__":
    unittest.main()
