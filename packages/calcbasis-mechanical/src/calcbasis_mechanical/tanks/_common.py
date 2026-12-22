"""Shared sources, inputs and small rules of the storage tank calculations (IDs T-1xxx to T-9xxx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

GRAVITY = 9.80665
WATER = 1000.0  # kg/m³
EDITION = "11th edition, June 2007, with Addenda 1 to 3 (2008, 2009, 2011) and the errata of October 2011"
API_URL = "https://law.resource.org/pub/us/cfr/ibr/002/api.650.2007.pdf"
OTHER_EDITIONS = (
    "Follows API 650, 11th edition with Addendum 3 (2011). Later editions were not read; compare with the edition that "
    "applies to your tank."
)


def api650(section: str, note: str) -> Source:
    return Source(
        title=f"API Standard 650, Welded Tanks for Oil Storage, {EDITION}",
        publisher="American Petroleum Institute",
        license_status="method_cited",
        year=2011,
        section=section,
        url=API_URL,
        note=f"{note} Read in the copy that US federal regulations incorporate by reference (49 CFR 195).",
    )


def positive(name: str, text: str, unit: str | None, symbol: str, required: bool = True, **more) -> Param:
    return Param(
        name, text, unit=unit or "1", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True, **more
    )


def optional_zero(name: str, text: str, unit: str | None, symbol: str, reason: str, **more) -> Param:
    return Param(name, text, unit=unit or "1", symbol=symbol, default=0.0, default_reason=reason, hard_min=0.0, **more)


DIAMETER = positive("diameter", "Nominal tank diameter, at the centreline of the bottom shell course.", "m", "D")
GRAVITY_INPUT = positive(
    "specific_gravity", "Specific gravity of the stored liquid, water = 1.", None, "G", hard_max=3.0
)
CORROSION = optional_zero("corrosion_allowance", "Corrosion allowance.", "mm", "CA", "no corrosion allowance given")
JOINT = Param(
    "joint_efficiency",
    "Joint efficiency of the vertical welds.",
    symbol="E",
    default=1.0,
    default_reason="API 650, 5.6.3 has none; Appendix A uses 0.85, or 0.70 without spot radiography",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
WIND_SPEED = Param(
    "wind_speed",
    "Design wind speed, 3-second gust.",
    unit="km/hour",
    symbol="V",
    default=190.0,
    default_reason="the design wind speed of API 650, 5.2.1 k where the purchaser gives no other",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=500.0,
)


def courses(*extra: Param) -> Param:
    return Param(
        "courses",
        "Shell courses from the bottom up, one row for each course.",
        kind="table",
        min_rows=1,
        max_rows=30,
        fields=(
            positive("height", "Height of the course.", "m", "W_i"),
            positive("thickness", "Nominal thickness of the course.", "mm", "t_i"),
            *extra,
        ),
    )


def minimum_shell(diameter: float, bottom_course: bool) -> float:
    """Smallest nominal shell thickness in mm (API 650, 5.6.1.1 with note 4)."""
    if diameter < 15.0:
        return 6.0 if bottom_course and diameter > 3.2 else 5.0
    if diameter < 36.0:
        return 6.0
    return 8.0 if diameter <= 60.0 else 10.0


def exactly_one(calc_id: str, v: dict, *names: str) -> str:
    given = [name for name in names if v[name] is not None]
    if len(given) != 1:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: give exactly one of {', '.join(names)}.",
            hint=f"{len(given)} of them are given now.",
        )
    return given[0]


def plan_area(diameter: float) -> float:
    return math.pi * diameter**2 / 4.0
