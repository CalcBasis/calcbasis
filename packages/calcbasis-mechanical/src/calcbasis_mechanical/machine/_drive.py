"""Shared sources, inputs and geometry of the belt and chain drive calculations (M-60xx to M-63xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

GRAVITY = 9.80665

IS_2494 = Source(
    title="IS 2494 (Part 1):1994, V-belts — Endless V-belts for industrial purposes, Part 1: General purpose",
    publisher="Bureau of Indian Standards, 1994 (reaffirmed 1999)",
    license_status="cite_only",
    section="Annex A",
    url="https://law.resource.org/pub/in/bis/S01/is.2494.1.1994.pdf",
    note="Read for the number of belts (A-3.1), the arc of contact (A-4.1), the pitch length (A-5.1) and the centre "
    "distance (A-6.1). The tables of power ratings and correction factors are not reproduced.",
)
ISO_606 = Source(
    title="ISO 606:1982, Short-pitch transmission precision roller chains and chain wheels (as IS 2403:1991)",
    publisher="ISO, 1982; Bureau of Indian Standards, 1991",
    license_status="cite_only",
    section="5.2 to 5.4 and annex",
    url="https://law.resource.org/pub/in/bis/S01/is.2403.1991.pdf",
    note="Read in the identical Indian Standard. Later editions of ISO 606 were not read; compare with them where the "
    "wheel has to follow the current edition.",
)
GEOMETRY = Source(
    title="Geometry of a belt around two pulleys",
    license_status="own_derivation",
    note="Straight tangents and circular arcs: open belt L = 2·C·cos γ + π·(D + d)/2 + γ·(D − d) with "
    "sin γ = (D − d)/(2·C); crossed belt with D + d in place of D − d. The centre distance for a given length is "
    "found by bisection, not with the usual approximation.",
)
EYTELWEIN = Source(
    title="Belt friction (Euler and Eytelwein) with centrifugal force",
    license_status="own_derivation",
    note="Equilibrium of a belt element on the pulley: dT = μ·(T − q·v²)·dβ, so (T_1 − q·v²)/(T_2 − q·v²) = e^(μ·β). In "
    "a groove with the angle φ the two flanks carry the radial force and μ becomes μ/sin(φ/2).",
)


def positive(name: str, text: str, unit: str | None, symbol: str, required: bool = True, **more) -> Param:
    return Param(
        name, text, unit=unit or "1", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True, **more
    )


def whole(calc_id: str, value: float, what: str, least: int) -> int:
    if value != int(value) or value < least:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: {what} is {value:g}.",
            hint=f"Give a whole number of at least {least}.",
        )
    return int(value)


def exactly_one(calc_id: str, v: dict, *names: str) -> str:
    given = [name for name in names if v[name] is not None]
    if len(given) != 1:
        raise CalcError(
            "missing_input" if not given else "conflicting_inputs",
            f"{calc_id}: {'none' if not given else 'more than one'} of {', '.join(names)} is given.",
            hint=f"Give exactly one of {', '.join(names)}; the others are calculated.",
        )
    return given[0]


def length(small: float, large: float, centre: float, crossed: bool = False) -> float:
    """Length of the belt line around two pulleys."""
    span = large + small if crossed else large - small
    gamma = math.asin(span / (2.0 * centre))
    return 2.0 * centre * math.cos(gamma) + math.pi / 2.0 * (large + small) + gamma * span


def wraps(small: float, large: float, centre: float, crossed: bool = False) -> tuple[float, float]:
    """Arc of contact on the small and on the large pulley, in radians."""
    if crossed:
        arc = math.pi + 2.0 * math.asin((large + small) / (2.0 * centre))
        return arc, arc
    turn = 2.0 * math.asin((large - small) / (2.0 * centre))
    return math.pi - turn, math.pi + turn


def centre_distance(calc_id: str, small: float, large: float, belt: float, crossed: bool = False) -> float:
    """Centre distance for a belt line of the given length; the pulleys must not overlap."""
    low = (large + small) / 2.0
    if belt <= length(small, large, low, crossed):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: a length of {belt:.6g} mm is too short; the pulleys would touch or overlap.",
            hint=f"The length has to be more than {length(small, large, low, crossed):.6g} mm for these diameters.",
        )
    high = max(belt, 2.0 * low)
    for _ in range(200):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        low, high = (middle, high) if length(small, large, middle, crossed) < belt else (low, middle)
    return 0.5 * (low + high)


def check_apart(calc_id: str, small: float, large: float, centre: float) -> None:
    if centre <= (large + small) / 2.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: at a centre distance of {centre:.6g} mm the pulleys overlap.",
            hint=f"The centre distance has to be more than {(large + small) / 2.0:.6g} mm.",
        )


def check_order(calc_id: str, small: float, large: float) -> None:
    if small > large:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the small pulley ({small:g} mm) is larger than the large one ({large:g} mm).",
            hint="Swap the two diameters.",
        )


FRICTION = (
    positive("friction_coefficient", "Friction coefficient between belt and pulley, from the belt maker.", None, "μ"),
    positive("wrap_angle", "Arc of contact on the pulley that slips first, usually the small one.", "deg", "β"),
    Param(
        "groove_angle",
        "Included angle of the pulley groove of a V-belt. Leave out for a flat belt.",
        unit="deg",
        symbol="φ",
        required=False,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=180.0,
    ),
)
BELT_MASS = Param(
    "mass_per_length",
    "Mass of the belt per length, of all belts together. Zero leaves out the centrifugal force.",
    unit="kg/m",
    symbol="q",
    default=0.0,
    default_reason="slow drive, centrifugal force not counted",
    hard_min=0.0,
)


def tension_ratio(v: dict) -> tuple[float, float]:
    """Effective friction coefficient and e^(μ'·β)."""
    friction = v["friction_coefficient"]
    if v["groove_angle"] is not None:
        friction /= math.sin(math.radians(v["groove_angle"]) / 2.0)
    return friction, math.exp(friction * math.radians(v["wrap_angle"]))
