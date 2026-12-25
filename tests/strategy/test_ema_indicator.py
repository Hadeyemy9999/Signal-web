"""Unit tests for the EMA indicator (PLAN.md §6)."""
from __future__ import annotations

import unittest

from support import API_ROOT  # noqa: F401  (sets sys.path)

from app.indicators.ema import ema


class EmaTests(unittest.TestCase):
    def test_empty_series(self) -> None:
        self.assertEqual(ema([], 5), [])

    def test_single_value_is_seed(self) -> None:
        self.assertEqual(ema([42.0], 10), [42.0])

    def test_matches_hand_computed_reference(self) -> None:
        # period 4 -> alpha = 0.4
        # e0 = 10
        # e1 = .4*12 + .6*10   = 10.8
        # e2 = .4*11 + .6*10.8 = 10.88
        # e3 = .4*13 + .6*10.88 = 11.728
        out = ema([10.0, 12.0, 11.0, 13.0], 4)
        expected = [10.0, 10.8, 10.88, 11.728]
        self.assertEqual(len(out), 4)
        for got, want in zip(out, expected):
            self.assertAlmostEqual(got, want, places=12)

    def test_constant_series_stays_constant(self) -> None:
        out = ema([7.5] * 100, 15)
        for value in out:
            self.assertAlmostEqual(value, 7.5, places=12)

    def test_first_step_weight_is_two_over_period_plus_one(self) -> None:
        # period 15 -> alpha = 0.125: 100 -> 101 moves the EMA by 0.125
        out = ema([100.0, 101.0], 15)
        self.assertAlmostEqual(out[1], 100.125, places=12)

    def test_does_not_mutate_input(self) -> None:
        closes = [1.0, 2.0, 3.0]
        ema(closes, 2)
        self.assertEqual(closes, [1.0, 2.0, 3.0])

    def test_invalid_period(self) -> None:
        with self.assertRaises(ValueError):
            ema([1.0, 2.0], 0)


if __name__ == "__main__":
    unittest.main()
