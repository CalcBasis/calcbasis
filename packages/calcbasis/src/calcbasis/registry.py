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
        """Add a catalog-only entry. Ignored when a real calculation with that id is registered."""
        if entry.id in self._planned:
            raise ValueError(f"{entry.id} is already registered as planned.")
        if entry.id not in self._calcs:
            self._planned[entry.id] = entry
        return entry

    def planned(self) -> list[PlannedCalculation]:
        return [self._planned[calc_id] for calc_id in sorted(self._planned)]

    def planned_entry(self, calc_id: str) -> PlannedCalculation | None:
        return self._planned.get(calc_id)

    def register(self, calc: Calculation) -> Calculation:
        """Add a calculation. It takes the place of a planned entry with the same id.

        This is how a pack that ships later (for example a closed-tier pack loaded next to the
        open one) turns a catalog-only entry into a calculation that can be run. The order in
        which the packs are imported does not matter.
        """
        self._planned.pop(calc.id, None)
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
        # Planned entries are catalog-only: to callers they do not exist until they can be run.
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

        Only calculations that can be run are returned. Planned entries appear in the generated
        catalog files, not here.
        """
        tokens = [t for t in re.split(r"[^0-9a-zA-Z一-鿿]+", query.lower()) if t]
        scored: list[tuple[float, str, Calculation]] = []
        for calc in self.latest():
            if pack and calc.pack != pack:
                continue
            if not tokens:
                scored.append((0.0, calc.id, calc))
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
                scored.append((-score, calc.id, calc))
        scored.sort(key=lambda item: item[:2])
        return [calc.summary_dict() for *_, calc in scored[: max(1, limit)]]


default_registry = Registry()


def register(calc: Calculation) -> Calculation:
    """Register a calculation in the default registry."""
    return default_registry.register(calc)


def register_planned(entry: PlannedCalculation) -> PlannedCalculation:
    """Register a planned (not yet runnable) catalog entry in the default registry."""
    return default_registry.register_planned(entry)
