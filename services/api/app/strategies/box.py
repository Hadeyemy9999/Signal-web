"""The StrategyBox: the registry new strategy scripts plug into.

Adding a strategy is deliberately two steps:

1. Create ``app/strategies/implementations/<your_strategy>.py``.
2. Subclass ``Strategy`` and decorate the class with ``@strategy_box.register``.

``discover()`` imports every module in that package, so the new strategy is
listed by ``list()``, loadable by ``load(id)`` and usable by the scanner,
worker and backtester without touching any existing file.
"""
from __future__ import annotations

import importlib
import pkgutil
from typing import Any, Iterator

from app.strategies.base import Strategy
from app.strategies.errors import InvalidStrategyParams, StrategyNotRegistered

IMPLEMENTATIONS_PACKAGE = "app.strategies.implementations"

#: Every class registered through any box in this process. When a module in
#: ``implementations/`` is imported, its ``@strategy_box.register`` decorator
#: records the class here; every box's ``discover()`` then instantiates it.
_MODULE_REGISTRATIONS: list[type[Strategy]] = []


class StrategyBox:
    """Version-aware registry of strategy implementations."""

    def __init__(self) -> None:
        self._instances: dict[tuple[str, str], Strategy] = {}
        self._discovered = False

    # -- registration -----------------------------------------------------
    def register(self, strategy_cls: type[Strategy]) -> type[Strategy]:
        """Class decorator: instantiate with documented defaults and store."""
        self._add(strategy_cls)
        if strategy_cls not in _MODULE_REGISTRATIONS:
            _MODULE_REGISTRATIONS.append(strategy_cls)
        return strategy_cls

    def _add(self, strategy_cls: type[Strategy]) -> None:
        if any(type(inst) is strategy_cls for inst in self._instances.values()):
            return  # same class again (e.g. module reload) is harmless
        instance = strategy_cls()  # validates its own defaults in __init__
        key = (instance.strategy_id, instance.version)
        existing = self._instances.get(key)
        if existing is not None and type(existing) is not strategy_cls:
            raise InvalidStrategyParams(
                f"duplicate registration for {key}: "
                f"{type(existing).__name__} vs {strategy_cls.__name__}"
            )
        self._instances[key] = instance

    def discover(self) -> "StrategyBox":
        """Import every implementation module and register what they define."""
        if self._discovered:
            return self
        package = importlib.import_module(IMPLEMENTATIONS_PACKAGE)
        for module in pkgutil.iter_modules(package.__path__):
            if module.name.startswith("_"):
                continue
            importlib.import_module(f"{IMPLEMENTATIONS_PACKAGE}.{module.name}")
        for strategy_cls in list(_MODULE_REGISTRATIONS):
            self._add(strategy_cls)
        self._discovered = True
        return self

    # -- lookup -----------------------------------------------------------
    def load(
        self,
        strategy_id: str,
        version: str | None = None,
        params: dict[str, Any] | None = None,
    ) -> Strategy:
        """Return a strategy instance, optionally with overridden parameters.

        With ``version=None`` the highest registered semver is chosen.
        ``params`` never mutates the registered default instance.
        """
        self.discover()
        matches = [
            (ver, strat)
            for (sid, ver), strat in self._instances.items()
            if sid == strategy_id and (version is None or ver == version)
        ]
        if not matches:
            known = ", ".join(f"{sid}@{ver}" for sid, ver in sorted(self._instances))
            raise StrategyNotRegistered(
                f"strategy {strategy_id!r} version {version!r} not registered; known: {known}"
            )
        _, strategy = max(matches, key=lambda item: _semver_key(item[0]))
        if not params:
            return strategy
        return type(strategy)(**{**dict(strategy.default_params), **params})

    def list(self) -> list[dict[str, Any]]:
        self.discover()
        return [s.describe() for s in self._sorted_instances()]

    def __iter__(self) -> Iterator[Strategy]:
        self.discover()
        return iter(self._sorted_instances())

    def __len__(self) -> int:
        self.discover()
        return len(self._instances)

    def _sorted_instances(self) -> list[Strategy]:
        return [
            strat
            for (_, _), strat in sorted(
                self._instances.items(),
                key=lambda item: (item[0][0], _semver_key(item[0][1])),
            )
        ]


def _semver_key(version: str) -> tuple[int, ...]:
    try:
        return tuple(int(part) for part in version.split("."))
    except ValueError as exc:  # pragma: no cover - registration-time guard
        raise InvalidStrategyParams(f"version must be numeric semver: {version!r}") from exc


#: Process-wide default box. Import this from workers, API and backtests.
strategy_box = StrategyBox()

__all__ = ["StrategyBox", "strategy_box", "IMPLEMENTATIONS_PACKAGE"]
