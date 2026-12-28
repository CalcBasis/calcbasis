"""Registry of calculations, keyed by id and version (version locking, PRD FR-4)."""

from __future__ import annotations

import importlib
import re
from typing import Any

from . import errors
from .errors import CalcError
from .model import Calculation, LazyCalculation, PlannedCalculation
from .search import SearchIndex, build_index


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


class Registry:
    def __init__(self) -> None:
        self._calcs: dict[str, dict[str, Calculation | LazyCalculation]] = {}
        self._planned: dict[str, PlannedCalculation] = {}
        self._groups: dict[str, dict[str, str]] = {}
        self._calc_groups: dict[str, str] = {}
        self._extra_keywords: dict[str, tuple[str, ...]] = {}
        self._synonyms: list[tuple[str, ...]] = []
        self._names_zh: dict[str, str] = {}
        self._query_hints: list[tuple[str, str]] = []
        self._pinyin = ""
        self._index: SearchIndex | None = None

    def add_search_terms(
        self,
        groups: dict[str, dict[str, str]] | None = None,
        calc_groups: dict[str, str] | None = None,
        keywords: dict[str, tuple[str, ...]] | None = None,
        synonyms: list[tuple[str, ...]] | tuple[tuple[str, ...], ...] | None = None,
        names_zh: dict[str, str] | None = None,
        query_hints: list[tuple[str, str]] | tuple[tuple[str, str], ...] | None = None,
        pinyin: str | None = None,
    ) -> None:
        """Let a pack tell search about its groups, extra keywords per id and synonym groups.

        Ids may belong to calculations that another pack registers (closed-tier ones, for example).
        ``query_hints`` are (regular expression, word) pairs applied to the lower-cased query: a size or
        designation that implies a subject is replaced by it ("m16" -> "bolt").
        ``pinyin`` is the table for correcting Chinese by sound: a syllable and its characters per line.
        """
        for key, info in (groups or {}).items():
            self._groups.setdefault(key, {}).update(info)
        self._calc_groups.update(calc_groups or {})
        for calc_id, words in (keywords or {}).items():
            self._extra_keywords[calc_id] = self._extra_keywords.get(calc_id, ()) + tuple(words)
        self._synonyms.extend(tuple(group) for group in (synonyms or ()))
        self._names_zh.update(names_zh or {})
        self._query_hints.extend((str(p), str(w)) for p, w in (query_hints or ()))
        self._pinyin = pinyin or self._pinyin
        self._index = None

    def name_zh(self, calc_id: str) -> str | None:
        """Chinese name of a calculation, if a pack gave one (for search and the catalog)."""
        return self._names_zh.get(calc_id)

    def group_of(self, calc_id: str) -> str | None:
        return self._calc_groups.get(calc_id)

    def search_keywords(self, calc_id: str) -> tuple[str, ...]:
        """Keywords that search uses for an id: the calculation's own plus those a pack added."""
        entry = self._planned.get(calc_id)
        own = entry.keywords if entry else (self.get(calc_id).keywords if calc_id in self._calcs else ())
        extra = tuple(k for k in self._extra_keywords.get(calc_id, ()) if k not in own)
        return tuple(own) + extra

    def index(self) -> SearchIndex:
        """Search index over runnable calculations and hosted-only catalog entries (built once)."""
        if self._index is None:
            entries: list[Calculation | LazyCalculation | PlannedCalculation] = [
                versions[self.versions(calc_id)[-1]] for calc_id, versions in sorted(self._calcs.items())
            ]
            entries += [p for p in self.planned() if p.availability == "hosted"]
            self._index = build_index(
                entries,
                groups=self._groups,
                calc_groups=self._calc_groups,
                extra_keywords=self._extra_keywords,
                synonyms=self._synonyms,
                names_zh=self._names_zh,
                hints=self._query_hints,
                pinyin=self._pinyin,
            )
        return self._index

    def register_planned(self, entry: PlannedCalculation) -> PlannedCalculation:
        """Add a catalog-only entry. Ignored when a real calculation with that id is registered."""
        if entry.id in self._planned:
            raise ValueError(f"{entry.id} is already registered as planned.")
        if entry.id not in self._calcs:
            self._planned[entry.id] = entry
        self._index = None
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
        if isinstance(versions.get(calc.version), LazyCalculation):  # its module is imported now
            versions[calc.version] = calc
            return calc
        if calc.version in versions:
            raise ValueError(f"{calc.id} version {calc.version} is already registered.")
        versions[calc.version] = calc
        self._index = None
        return calc

    def register_lazy(self, entry: LazyCalculation) -> LazyCalculation:
        """Add a calculation whose module is imported the first time it is described or run."""
        self._planned.pop(entry.id, None)
        versions = self._calcs.setdefault(entry.id, {})
        if entry.version in versions:
            raise ValueError(f"{entry.id} version {entry.version} is already registered.")
        versions[entry.version] = entry
        self._index = None
        return entry

    def _load(self, calc_id: str, version: str) -> Calculation:
        entry = self._calcs[calc_id][version]
        if isinstance(entry, LazyCalculation):
            importlib.import_module(entry.module)  # replaces the entry, see register
            entry = self._calcs[calc_id][version]
            if isinstance(entry, LazyCalculation):
                raise RuntimeError(f"{entry.module} does not register {calc_id} version {version}.")
        return entry

    def versions(self, calc_id: str) -> list[str]:
        return sorted(self._calcs.get(calc_id, {}), key=_version_key)

    def ids(self) -> list[str]:
        return sorted(self._calcs)

    def full_id(self, calc_id: str) -> str:
        """The registered id for ``calc_id`` written without its pack or in another case ("b-02-long").

        Anything that is not exactly one calculation comes back unchanged.
        """
        if not isinstance(calc_id, str) or calc_id in self._calcs:
            return calc_id
        wanted = calc_id.strip().lower()
        hosted = [entry.id for entry in self._planned.values() if entry.availability == "hosted"]
        found = [
            known for known in (*self._calcs, *hosted) if wanted in (known.lower(), known.lower().split("/", 1)[-1])
        ]
        return found[0] if len(found) == 1 else calc_id

    def get(self, calc_id: str, version: str | None = None) -> Calculation:
        calc_id = self.full_id(calc_id)
        versions = self._calcs.get(calc_id)
        entry = self._planned.get(calc_id)
        if not versions and entry is not None and entry.availability == "hosted":
            raise CalcError(
                errors.HOSTED_ONLY,
                f"{calc_id} ({entry.name}) runs on the hosted CalcBasis service only. It is closed-source and "
                "not part of this installation.",
                hint="Connect to the hosted MCP server at https://mcp.calcbasis.com/mcp to describe or run it, or "
                "call search_calculations for a calculation with availability 'available'.",
            )
        # Planned entries are catalog-only: to callers they do not exist until they can be run.
        if not versions:
            matches = self.search(calc_id, limit=3)
            raise CalcError(
                errors.UNKNOWN_CALCULATION,
                f'There is no calculation with id "{calc_id}".',
                hint="Call search_calculations to find the right id."
                + (" Did you mean: " + ", ".join(m["id"] for m in matches) + "?" if matches else ""),
                details={"closest": [{"id": m["id"], "name": m["name"]} for m in matches]},
            )
        if version is None:
            return self._load(calc_id, self.versions(calc_id)[-1])
        if version not in versions:
            raise CalcError(
                errors.VERSION_NOT_AVAILABLE,
                f'Version "{version}" of {calc_id} is not available.',
                hint="Omit the version to use the latest, or pick one of the available versions.",
                details={"available_versions": self.versions(calc_id)},
            )
        return self._load(calc_id, version)

    def latest(self) -> list[Calculation]:
        return [self.get(calc_id) for calc_id in self.ids()]

    def search(
        self,
        query: str,
        limit: int = 10,
        pack: str | None = None,
        group: str | None = None,
        standard: str | None = None,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        """Ranked search; see :mod:`calcbasis.search`. Empty query lists everything.

        Runnable calculations and hosted-only entries are returned. Planned entries appear in the
        generated catalog files, not here.
        """
        found = self.search_full(query, limit=limit, pack=pack, group=group, standard=standard, offset=offset)
        return found["calculations"]

    def search_full(
        self,
        query: str,
        limit: int = 10,
        pack: str | None = None,
        group: str | None = None,
        standard: str | None = None,
        offset: int = 0,
    ) -> dict[str, Any]:
        """Like :meth:`search`, with totals, matches per group, paging and spelling corrections."""
        return self.index().search(query, limit=limit, pack=pack, group=group, standard=standard, offset=offset)


default_registry = Registry()


def register(calc: Calculation) -> Calculation:
    """Register a calculation in the default registry."""
    return default_registry.register(calc)


def register_planned(entry: PlannedCalculation) -> PlannedCalculation:
    """Register a planned (not yet runnable) catalog entry in the default registry."""
    return default_registry.register_planned(entry)
