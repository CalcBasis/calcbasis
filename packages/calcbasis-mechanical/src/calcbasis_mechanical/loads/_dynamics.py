"""Shared pieces for the structural dynamics calculations."""

from __future__ import annotations

from calcbasis import CalcError, Source

GRAVITY = 9.80665  # m/s²


def derivation(section: str, note: str) -> Source:
    return Source(
        title="Structural dynamics from the equation of motion",
        publisher="CalcBasis",
        license_status="own_derivation",
        section=section,
        note="Own derivation: " + note,
    )


def exactly_one(v, calc_id: str, names: tuple[str, ...]) -> str:
    given = [n for n in names if v[n] is not None]
    if len(given) != 1:
        raise CalcError(
            "missing_input" if not given else "conflicting_inputs",
            f"{calc_id}: give exactly one of {', '.join(names)}.",
            hint="The others follow from it.",
        )
    return given[0]
