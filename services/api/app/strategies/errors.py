"""Errors raised by the strategy layer."""


class StrategyError(Exception):
    """Base class for strategy-layer failures."""


class StrategyNotRegistered(StrategyError):
    """Unknown strategy id or version requested from the StrategyBox."""


class InvalidStrategyParams(StrategyError, ValueError):
    """Strategy parameters are outside their allowed ranges or inconsistent."""


class StrategyNotApplicable(StrategyError, ValueError):
    """Strategy does not support the given timeframe/instrument."""


class InvalidStrategyInput(StrategyError, ValueError):
    """Candles handed to the strategy violate data-integrity rules.

    The live validator maps this to a rejection reason code (never a signal).
    """


class InsufficientCandles(InvalidStrategyInput):
    """Fewer candles than the strategy's evaluation window requires."""
