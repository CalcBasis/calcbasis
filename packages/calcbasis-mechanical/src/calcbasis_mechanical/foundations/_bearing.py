"""Sources and soil pressures shared by the classic bearing capacity methods."""

from __future__ import annotations

import math

from calcbasis import CalcError

from ._gb import _read, not_negative, positive

WATER = 9.80665  # kN/m3

ufc_mechanics = _read(
    "UFC 3-220-20, Foundations and Earth Structures",
    "U.S. Department of Defense",
    2025,
    "https://www.wbdg.org/dod/ufc/ufc-3-220-20",
)
is6403 = _read(
    "IS 6403:1981, Code of practice for determination of bearing capacity of shallow foundations",
    "Bureau of Indian Standards",
    1981,
    "https://law.resource.org/pub/in/bis/S03/is.6403.1981.pdf",
)
is1904 = _read(
    "IS 1904:1986, Code of practice for design and construction of foundations in soils: General requirements",
    "Bureau of Indian Standards",
    1986,
    "https://law.resource.org/pub/in/bis/S03/is.1904.1986.pdf",
)
gec3 = _read(
    "FHWA-NHI-11-032, Geotechnical Engineering Circular No. 3, LRFD Seismic Analysis and Design of Transportation Geotechnical Features and Structural Foundations",
    "Federal Highway Administration",
    2011,
    "https://rosap.ntl.bts.gov/view/dot/40372",
)
en1998 = _read(
    "EN 1998-5:2004, Eurocode 8, Design of structures for earthquake resistance, Part 5, Foundations, retaining structures and geotechnical aspects",
    "CEN",
    2004,
    "https://www.phd.eng.br/",
)

UNIT_WEIGHT = positive(
    "unit_weight", "Total unit weight of the soil beside and below the footing.", "kN/m**3", "γ", hard_max=30.0
)
WATER_DEPTH = not_negative(
    "water_depth",
    "Depth of the water table below the ground. Without it, no water near the footing.",
    "m",
    "D_w",
    False,
)
SAFETY = positive(
    "safety_factor",
    "Safety factor on the ultimate pressure.",
    "1",
    "F_S",
    False,
    default=3.0,
    default_reason="usual value for footings; it is also used in the examples of UFC 3-220-20, 5-3.5",
    soft_min=2.0,
    range_reason="usual values are 2.5 to 3.5",
)


def capacity_factors(angle_deg: float) -> tuple[float, float]:
    """N_c and N_q after Prandtl and Reissner."""
    if angle_deg <= 0.0:
        return 2.0 + math.pi, 1.0
    phi = math.radians(angle_deg)
    nq = math.exp(math.pi * math.tan(phi)) * math.tan(math.pi / 4.0 + phi / 2.0) ** 2
    return (nq - 1.0) / math.tan(phi), nq


def soil_weights(gamma: float, depth: float, width: float, water: float | None, calc_id: str) -> tuple[float, float]:
    """Effective pressure beside the base and mean effective unit weight below it (UFC 3-220-20, Figure 5-6)."""
    if water is None or water >= depth + width:
        return gamma * depth, gamma
    if gamma <= WATER:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: soil below water must weigh more than water.",
            hint="unit_weight is the total unit weight, with the water in the voids.",
        )
    if water >= depth:
        return gamma * depth, gamma - WATER * (depth + width - water) / width
    return gamma * depth - WATER * (depth - water), gamma - WATER


def refuse_no_strength(cohesion: float, angle: float, calc_id: str) -> None:
    if cohesion == 0.0 and angle == 0.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: a soil with neither cohesion nor friction carries nothing.",
            hint="Clay under quick loading has a friction angle of 0 and its undrained strength as cohesion.",
        )
