"""Strategy contract shared by every strategy in the StrategyBox."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Mapping, Sequence

from app.market_data.models import Candle


class Direction(str, Enum):
    CALL = "CALL"  # UP / buy
    PUT = "PUT"    # DOWN / sell


@dataclass(frozen=True, slots=True)
class StrategyContext:
    """Everything a strategy may look at when evaluating one closed candle.

    ``candles`` must be completed candles in strictly ascending time order,
    with the evaluation candle last. Strategies are pure functions of this
    context: no I/O, no clocks, no hidden state (PLAN.md §2 determinism).
    """

    instrument: str
    timeframe: str
    candles: Sequence[Candle]


@dataclass(frozen=True, slots=True)
class SignalCandidate:
    """A validated-shape proposal emitted by a strategy.

    It is not yet a *signal*: the signal validator (PLAN.md §5.4) still checks
    freshness, duplicates, stage approval, session filters and global pause.
    """

    strategy_id: str
    strategy_version: str
    strategy_name: str
    instrument: str
    timeframe: str
    direction: Direction
    candle_open_time: datetime       # timestamp of the candle that produced it
    generated_at: datetime           # candle close time (UTC) = when we know it
    reference_price: float           # close of the signal candle
    expiry_minutes: int
    expiry_at: datetime              # generated_at + expiry_minutes
    params: Mapping[str, Any] = field(default_factory=dict)
    diagnostics: Mapping[str, Any] = field(default_factory=dict)

    @property
    def event_key(self) -> str:
        """Natural identity of this market event (dedup before provider hash).

        The full idempotency key stored on ``signals`` is
        ``SHA256(provider | event_key)`` (PLAN.md §8, docs/SIGNAL_LIFECYCLE.md).
        """
        stamp = self.candle_open_time.isoformat().replace("+00:00", "Z")
        return (
            f"{self.strategy_id}@{self.strategy_version}|{self.instrument}|"
            f"{self.timeframe}|{stamp}|{self.direction.value}"
        )

    def snapshot(self) -> dict[str, Any]:
        """JSON-serialisable audit snapshot stored with the signal."""
        data = asdict(self)
        data["direction"] = self.direction.value
        data["candle_open_time"] = self.candle_open_time.isoformat()
        data["generated_at"] = self.generated_at.isoformat()
        data["expiry_at"] = self.expiry_at.isoformat()
        return data


class Strategy(ABC):
    """Base class every strategy module implements and registers."""

    #: stable identifier, e.g. "ema_15_50_crossover"
    strategy_id: str
    #: semver of the *rules*; bump whenever rules or defaults change
    version: str
    name: str
    description: str
    #: timeframes this strategy may be evaluated on, e.g. ("1m",)
    supported_timeframes: tuple[str, ...]
    #: smallest candle window this strategy can evaluate
    min_candles: int
    #: default parameter values (also the documented defaults)
    default_params: Mapping[str, Any]

    @property
    def window_size(self) -> int:
        """Most-recent completed candles an evaluation needs (sliding window)."""
        return self.min_candles

    @abstractmethod
    def evaluate(self, ctx: StrategyContext) -> SignalCandidate | None:
        """Evaluate the latest candle in ``ctx`` and return a candidate or None."""

    def params_snapshot(self) -> dict[str, Any]:
        return dict(self.default_params)

    def describe(self) -> dict[str, Any]:
        """Registry/API listing entry."""
        return {
            "strategy_id": self.strategy_id,
            "version": self.version,
            "name": self.name,
            "description": self.description,
            "supported_timeframes": list(self.supported_timeframes),
            "min_candles": self.min_candles,
            "params": dict(self.default_params),
        }
