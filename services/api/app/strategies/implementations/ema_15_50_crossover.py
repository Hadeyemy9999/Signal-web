"""EMA 15 x EMA 50 crossover strategy (the first StrategyBox strategy).

Owner-approved rules (docs/strategies/EMA_15_50_CROSSOVER_1M.md):

* Timeframe: 1m only, evaluated on CLOSED candles.
* Fast EMA = EMA(15) of close, Slow EMA = EMA(50) of close.
* CALL/UP  when EMA15 crosses ABOVE EMA50 at a 1m close
  (previous candle: fast <= slow, this candle: fast > slow).
* PUT/DOWN when EMA15 crosses BELOW EMA50 at a 1m close
  (previous candle: fast >= slow, this candle: fast < slow).
* Crossover gate: exactly one signal per crossing. While the spread keeps
  the same sign no signal is produced, so a trend never repeats.
* Duration: 15 minutes from the signal candle's close (``expiry_at``).
* Reference price: close of the signal candle.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import timedelta
from typing import Any

from app.indicators.ema import ema
from app.market_data.models import Candle, timeframe_delta
from app.strategies.base import (
    Direction,
    SignalCandidate,
    Strategy,
    StrategyContext,
)
from app.strategies.box import strategy_box
from app.strategies.errors import (
    InsufficientCandles,
    InvalidStrategyInput,
    InvalidStrategyParams,
    StrategyNotApplicable,
)

SUPPORTED_TIMEFRAMES: tuple[str, ...] = ("1m",)

# Allowed parameter ranges. Values outside these ranges are rejected so an
# accidental edit can never silently turn into a different, untested strategy.
PARAM_BOUNDS: dict[str, tuple[int, int]] = {
    "fast_period": (2, 100),
    "slow_period": (3, 400),
    "lookback_candles": (200, 5000),
    "expiry_minutes": (1, 60),
}


@dataclass(frozen=True)
class EmaCrossoverParams:
    """Parameters of the EMA 15/50 crossover strategy.

    ``lookback_candles`` is the fixed EMA evaluation window. Because the EMA
    is seeded from the first close of the window, both live evaluation and
    backtesting always use the last ``lookback_candles`` completed candles;
    that makes live and historical results identical for identical inputs.
    At the default 500 candles the seed's residual weight on EMA(50) is
    (1 - 2/51)^500 ~= 4e-5, i.e. numerically negligible.
    """

    fast_period: int = 15
    slow_period: int = 50
    lookback_candles: int = 500
    expiry_minutes: int = 15

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            lo, hi = PARAM_BOUNDS[name]
            if not isinstance(value, int) or isinstance(value, bool):
                raise InvalidStrategyParams(f"{name} must be an integer")
            if not lo <= value <= hi:
                raise InvalidStrategyParams(
                    f"{name}={value} outside allowed range [{lo}, {hi}]"
                )
        if self.fast_period >= self.slow_period:
            raise InvalidStrategyParams("fast_period must be smaller than slow_period")
        # Enough history for a stable seed plus the previous candle pair.
        if self.lookback_candles < 2 * self.slow_period:
            raise InvalidStrategyParams(
                "lookback_candles must be >= 2 * slow_period so the EMA seed is stable"
            )

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@strategy_box.register
class EmaCrossoverStrategy(Strategy):
    strategy_id = "ema_15_50_crossover"
    version = "1.0.0"
    name = "15/50 EMA Crossover (1m)"
    description = (
        "EMA(15) of close crossing EMA(50) of close on a closed 1-minute candle. "
        "Cross above -> CALL/UP, cross below -> PUT/DOWN. One signal per crossing. "
        "15-minute evaluation horizon."
    )
    supported_timeframes = SUPPORTED_TIMEFRAMES
    min_candles = EmaCrossoverParams().lookback_candles

    def __init__(self, **overrides: Any) -> None:
        params = EmaCrossoverParams(**overrides) if overrides else EmaCrossoverParams()
        self.params = params
        self.default_params = params.as_dict()

    @property
    def window_size(self) -> int:
        """Number of most-recent completed candles needed for an evaluation."""
        return self.params.lookback_candles

    # -- evaluation -------------------------------------------------------
    def evaluate(self, ctx: StrategyContext) -> SignalCandidate | None:
        self._check_context(ctx)
        window = list(ctx.candles[-self.window_size:])
        closes = [c.close for c in window]

        fast = ema(closes, self.params.fast_period)
        slow = ema(closes, self.params.slow_period)
        prev_diff = fast[-2] - slow[-2]
        cur_diff = fast[-1] - slow[-1]

        if prev_diff <= 0.0 and cur_diff > 0.0:
            direction = Direction.CALL
        elif prev_diff >= 0.0 and cur_diff < 0.0:
            direction = Direction.PUT
        else:
            return None  # inside an ongoing trend, or perfectly flat: no repeat

        last = window[-1]
        generated_at = last.close_time
        return SignalCandidate(
            strategy_id=self.strategy_id,
            strategy_version=self.version,
            strategy_name=self.name,
            instrument=ctx.instrument,
            timeframe=ctx.timeframe,
            direction=direction,
            candle_open_time=last.open_time,
            generated_at=generated_at,
            reference_price=last.close,
            expiry_minutes=self.params.expiry_minutes,
            expiry_at=generated_at + timedelta(minutes=self.params.expiry_minutes),
            params=self.params.as_dict(),
            diagnostics={
                "ema_fast": fast[-1],
                "ema_slow": slow[-1],
                "prev_diff": prev_diff,
                "cur_diff": cur_diff,
                "fast_period": self.params.fast_period,
                "slow_period": self.params.slow_period,
                "window_size": self.window_size,
            },
        )

    # -- guards -----------------------------------------------------------
    def _check_context(self, ctx: StrategyContext) -> None:
        if ctx.timeframe not in self.supported_timeframes:
            raise StrategyNotApplicable(
                f"{self.strategy_id}@{self.version} supports {self.supported_timeframes}, "
                f"not {ctx.timeframe!r}"
            )
        candles = ctx.candles
        if len(candles) < self.window_size:
            raise InsufficientCandles(
                f"need {self.window_size} completed candles, got {len(candles)}"
            )
        expected: Candle | None = None
        step = timeframe_delta(ctx.timeframe)
        for candle in candles:
            if candle.instrument != ctx.instrument:
                raise InvalidStrategyInput("candle instrument does not match context")
            if candle.timeframe != ctx.timeframe:
                raise InvalidStrategyInput("candle timeframe does not match context")
            if not candle.is_complete:
                raise InvalidStrategyInput("incomplete candle in evaluation window")
            if expected is not None and candle.open_time != expected.open_time + step:
                raise InvalidStrategyInput(
                    "evaluation window is not contiguous at "
                    f"{candle.open_time.isoformat()}"
                )
            expected = candle
