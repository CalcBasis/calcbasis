"""JSON-in, JSON-out facade used by every transport (stdio MCP, Workers, containers).

Functions here never raise for a bad request: they return
``{"status": "error", "error": {code, message, hint, details}}`` so the agent
can read what to fix.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Mapping
from typing import Any

from . import editions, errors, issue_report, units
from ._version import DISCLAIMER, ENGINE_VERSION
from .errors import CalcError
from .registry import Registry, default_registry
from .runner import run


def _safe(fn: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    try:
        return fn()
    except CalcError as exc:
        return {"status": "error", "error": exc.to_dict(), "engine_version": ENGINE_VERSION}
    except Exception as exc:  # defect in a formula or the engine; never leak a traceback
        return {
            "status": "error",
            "error": {
                "code": errors.INTERNAL_ERROR,
                "message": f"Unexpected engine error ({type(exc).__name__}).",
                "hint": "This is a defect. Please report it at https://github.com/calcbasis/calcbasis/issues.",
            },
            "engine_version": ENGINE_VERSION,
        }


# Bump when the behaviour of the API changes without any calculation id or version changing, so that
# the fingerprint below still tells a new build from the one it replaces.
API_REVISION = 14


def catalog_fingerprint(registry: Registry | None = None) -> str:
    """Short hash of the API revision and every registered calculation id and version.

    Lets a deployment check that the build it just uploaded is the one answering.
    """
    reg = registry or default_registry
    listing = f"api@{API_REVISION}\n" + "\n".join(
        f"{calc_id}@{version}" for calc_id in reg.ids() for version in reg.versions(calc_id)
    )
    return hashlib.sha256(listing.encode("utf-8")).hexdigest()[:16]


def ping(registry: Registry | None = None) -> dict[str, Any]:
    reg = registry or default_registry
    return {
        "status": "ok",
        "engine": "calcbasis",
        "engine_version": ENGINE_VERSION,
        "calculations": len(reg.ids()),
        "catalog_fingerprint": catalog_fingerprint(reg),
    }


def search_calculations(
    query: str = "",
    limit: int = 5,
    pack: str | None = None,
    group: str | None = None,
    standard: str | None = None,
    offset: int = 0,
    registry: Registry | None = None,
) -> dict[str, Any]:
    reg = registry or default_registry

    def _do() -> dict[str, Any]:
        groups = reg.index().groups
        if group and reg.index().group_key(group) not in groups:
            raise CalcError(
                errors.INVALID_VALUE,
                f'There is no group "{group}".',
                hint="Leave group out, or use one of the group keys in details.",
                details={"groups": {key: info.get("name", key) for key, info in groups.items()}},
            )
        found = reg.search_full(
            query or "", limit=limit, pack=pack, group=group, standard=standard, offset=int(offset or 0)
        )
        more = found["next_offset"] is not None
        return {
            "status": "ok",
            "query": query,
            **({"group": group} if group else {}),
            **({"standard": standard} if standard else {}),
            "calculations": found["calculations"],
            "total_matches": found["total_matches"],
            "strong_matches": found["strong_matches"],
            "offset": found["offset"],
            **({"next_offset": found["next_offset"]} if more else {}),
            "matches_by_group": found["matches_by_group"],
            **({"spelling_corrections": found["spelling_corrections"]} if found["spelling_corrections"] else {}),
            **(
                {
                    "standards_not_found": found["standards_not_found"],
                    "standards_note": "No calculation cites "
                    + ", ".join(found["standards_not_found"])
                    + ". The results follow other standards: check the sources of a calculation in "
                    "describe_calculation before using it for that standard.",
                }
                if found.get("standards_not_found")
                else {}
            ),
            "total_available": len(reg.ids()),
            "next_step": "Call describe_calculation with an id before run_calculation."
            + (
                f" There are more matches: call again with offset {found['next_offset']} for the next page, or "
                "narrow the search with group (see matches_by_group) or standard."
                if more
                else ""
            ),
        }

    return _safe(_do)


def describe_calculation(
    calculation_id: str, version: str | None = None, registry: Registry | None = None
) -> dict[str, Any]:
    reg = registry or default_registry

    def _do() -> dict[str, Any]:
        calc = reg.get(calculation_id, version)
        # Not part of Calculation.describe(), which fills catalog.json: a new entry in EDITIONS marks many
        # calculations at once and must not rewrite the catalog.
        sources = getattr(calc, "sources", ())
        notice = editions.source_notice(sources) if sources else editions.notice(getattr(calc, "methods", ()))
        return {
            "status": "ok",
            **({"edition_notice": notice} if notice else {}),
            **calc.describe(),
            "available_versions": reg.versions(calculation_id),
            "engine_version": ENGINE_VERSION,
            "disclaimer": DISCLAIMER,
        }

    return _safe(_do)


def run_calculation(
    calculation_id: str,
    inputs: Mapping[str, Any] | None = None,
    output_units: Mapping[str, str] | None = None,
    calculation_version: str | None = None,
    engine_version: str | None = None,
    registry: Registry | None = None,
) -> dict[str, Any]:
    return _safe(
        lambda: run(
            calculation_id,
            inputs or {},
            output_units=output_units,
            calculation_version=calculation_version,
            engine_version=engine_version,
            registry=registry,
        )
    )


def convert_units(value: Any, from_unit: str, to_unit: str) -> dict[str, Any]:
    def _do() -> dict[str, Any]:
        converted = units.convert(value, from_unit, to_unit)
        return {
            "status": "ok",
            "input": {"value": value, "unit": from_unit},
            "result": {"value": converted, "unit": to_unit},
            "dimensionality": units.dimensionality(to_unit),
        }

    return _safe(_do)


def prepare_issue_report(summary: str = "", **report: Any) -> dict[str, Any]:
    """Validate a problem report and write the public issue for it. Sends nothing (see issue_report)."""

    def _do() -> dict[str, Any]:
        unknown = sorted(set(report) - issue_report.FIELDS)
        if unknown:
            raise CalcError(
                errors.UNKNOWN_INPUT,
                "Unknown report field(s): " + ", ".join(unknown) + ".",
                hint="Allowed fields: summary, " + ", ".join(sorted(issue_report.FIELDS)) + ".",
            )
        return issue_report.prepare(summary, **report)

    return _safe(_do)


METHODS: dict[str, Callable[..., dict[str, Any]]] = {
    "ping": ping,
    "search_calculations": search_calculations,
    "describe_calculation": describe_calculation,
    "run_calculation": run_calculation,
    "convert_units": convert_units,
    "prepare_issue_report": prepare_issue_report,
}


def dispatch(method: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Call an API method by name with keyword parameters (used by RPC transports)."""
    fn = METHODS.get(method)
    if fn is None:
        return {
            "status": "error",
            "error": {
                "code": "unknown_method",
                "message": f'Unknown method "{method}".',
                "hint": "Available: " + ", ".join(METHODS),
            },
        }
    try:
        return fn(**dict(params or {}))
    except TypeError as exc:
        return {
            "status": "error",
            "error": {
                "code": errors.INVALID_VALUE,
                "message": f"Bad parameters for {method}: {exc}",
            },
        }
