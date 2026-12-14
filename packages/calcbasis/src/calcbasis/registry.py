"""Registry of calculations, keyed by id and version (version locking, PRD FR-4)."""

from __future__ import annotations

import re
from typing import Any

from . import errors
from .errors import CalcError
from .model import Calculation, PlannedCalculation


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


class Registry:
    def __init__(self) -> None:
        self._calcs: dict[str, dict[str, Calculation]] = {}
        self._planned: dict[str, PlannedCalculation] = {}

    def register_planned(self, entry: PlannedCalculation) -> PlannedCalculation:
        if entry.id in self._calcs or entry.id in self._planned:
            raise ValueError(f"{entry.id} is already registered.")
        self._planned[entry.id] = entry
        return entry

    def planned(self) -> list[PlannedCalculation]:
        return [self._planned[calc_id] for calc_id in sorted(self._planned)]

    def planned_entry(self, calc_id: str) -> PlannedCalculation | None:
        return self._planned.get(calc_id)

    def register(self, calc: Calculation) -> Calculation:
        if calc.id in self._planned:
            raise ValueError(f"{calc.id} is registered as planned; remove the planned entry first.")
        versions = self._calcs.setdefault(calc.id, {})
        if calc.version in versions:
            raise ValueError(f"{calc.id} version {calc.version} is already registered.")
        versions[calc.version] = calc
        return calc

    def versions(self, calc_id: str) -> list[str]:
        return sorted(self._calcs.get(calc_id, {}), key=_version_key)

    def ids(self) -> list[str]:
        return sorted(self._calcs)

    def get(self, calc_id: str, version: str | None = None) -> Calculation:
        versions = self._calcs.get(calc_id)
        if not versions and calc_id in self._planned:
            entry = self._planned[calc_id]
            raise CalcError(
                errors.NOT_AVAILABLE,
                f"{calc_id} ({entry.name}) is planned for the {entry.tier} tier and cannot be run yet.",
                hint="Call describe_calculation for what it will cover, or search_calculations for calculations "
                "that are available now." + (" Related: " + ", ".join(entry.related) + "." if entry.related else ""),
                details={"tier": entry.tier, "availability": "planned", "related": list(entry.related)},
            )
        if not versions:
            matches = self.search(calc_id, limit=3)
            raise CalcError(
                errors.UNKNOWN_CALCULATION,
                f'There is no calculation with id "{calc_id}".',
                hint="Call search_calculations to find the right id."
                + (" Did you mean: " + ", ".join(m["id"] for m in matches) + "?" if matches else ""),
                details={"available_ids": self.ids()[:50]},
            )
        if version is None:
            return versions[self.versions(calc_id)[-1]]
        if version not in versions:
            raise CalcError(
                errors.VERSION_NOT_AVAILABLE,
                f'Version "{version}" of {calc_id} is not available.',
                hint="Omit the version to use the latest, or pick one of the available versions.",
                details={"available_versions": self.versions(calc_id)},
            )
        return versions[version]

    def latest(self) -> list[Calculation]:
        return [self.get(calc_id) for calc_id in self.ids()]

    def search(self, query: str, limit: int = 10, pack: str | None = None) -> list[dict[str, Any]]:
        """Keyword search over id, name, summary and keywords. Empty query lists everything.

        Planned entries are included and marked ``"availability": "planned"``; at equal relevance
        the calculations that can be run come first.
        """
        tokens = [t for t in re.split(r"[^0-9a-zA-Z一-鿿]+", query.lower()) if t]
        scored: list[tuple[float, int, str, Calculation | PlannedCalculation]] = []
        for calc in [*self.latest(), *self.planned()]:
            rank = int(isinstance(calc, PlannedCalculation))
            if pack and calc.pack != pack:
                continue
            if not tokens:
                scored.append((0.0, rank, calc.id, calc))
                continue
            fields = (
                (calc.id.lower(), 4.0),
                (calc.name.lower(), 3.0),
                (" ".join(calc.keywords).lower(), 3.0),
                (calc.summary.lower(), 1.0),
            )
            score = 0.0
            for token in tokens:
                for text, weight in fields:
                    if token in text:
                        score += weight
            if score > 0:
                scored.append((-score, rank, calc.id, calc))
        scored.sort(key=lambda item: item[:3])
        return [calc.summary_dict() for *_, calc in scored[: max(1, limit)]]


default_registry = Registry()


def register(calc: Calculation) -> Calculation:
    """Register a calculation in the default registry."""
    return default_registry.register(calc)


def register_planned(entry: PlannedCalculation) -> PlannedCalculation:
    """Register a planned (not yet runnable) catalog entry in the default registry."""
    return default_registry.register_planned(entry)
