"""Strategy layer: contract, StrategyBox registry, engine and implementations."""
from app.strategies.base import (
    Direction,
    SignalCandidate,
    Strategy,
    StrategyContext,
)
from app.strategies.box import StrategyBox, strategy_box
from app.strategies.engine import ScanResult, evaluate_latest, scan
from app.strategies.errors import (
    InsufficientCandles,
    InvalidStrategyInput,
    InvalidStrategyParams,
    StrategyError,
    StrategyNotApplicable,
    StrategyNotRegistered,
)

__all__ = [
    "Direction",
    "SignalCandidate",
    "Strategy",
    "StrategyContext",
    "StrategyBox",
    "strategy_box",
    "ScanResult",
    "evaluate_latest",
    "scan",
    "InsufficientCandles",
    "InvalidStrategyInput",
    "InvalidStrategyParams",
    "StrategyError",
    "StrategyNotApplicable",
    "StrategyNotRegistered",
]
