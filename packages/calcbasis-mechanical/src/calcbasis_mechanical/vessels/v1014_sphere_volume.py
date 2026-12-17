"""mechanical/V-1014 — volume and partial volume of a spherical vessel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from .v1011_head_geometry import INSIDE_DIAMETER
from .v1012_horizontal_vessel_volume import LIQUID_LEVEL, LIQUID_VOLUME, OUTPUTS, finish, level_or_volume

CALC_ID = "mechanical/V-1014"

GEOMETRY = Source(
    title="Volume and surface of a spherical cap, V = π·h²·(3·R − h)/3, A = 2·π·R·h (solid geometry)",
    license_status="public_domain",
    note="On 2026-12-17 the cap volume was compared with the documented example of the open-source fluids "
    "library (C. Bell, MIT licence), V_partial_sphere(D=1, h=0.7) = 0.41050144 m³, which cites MathWorld, "
    "Spherical Cap.",
    url="https://mathworld.wolfram.com/SphericalCap.html",
)


def _formula(v, ctx):
    radius = v["inside_diameter"] / 2.0
    level, volume = level_or_volume(v, CALC_ID)

    def volume_at(h: float) -> float:
        return math.pi * h * h * (3.0 * radius - h) / 3.0

    out = finish(volume_at, level, volume, 2.0 * radius, CALC_ID)
    out["wetted_area"] = 2.0 * math.pi * radius * out["liquid_level_result"] * 1e-6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Spherical vessel volume and partial volume",
        version="1.0.0",
        summary=(
            "Liquid volume in a spherical vessel filled to a given level, or the level for a given volume, "
            "with the full volume, the fill fraction and the wetted inside surface."
        ),
        keywords=(
            "sphere volume",
            "spherical tank",
            "partial volume",
            "spherical cap",
            "storage sphere capacity",
            "wetted area",
            "球罐容积",
            "球罐充装体积",
            "球形容器液位",
            "球缺体积",
        ),
        inputs=(INSIDE_DIAMETER, LIQUID_LEVEL, LIQUID_VOLUME),
        outputs=(
            *OUTPUTS,
            Output("wetted_area", "Inside surface in contact with the liquid.", "m**2", "A_w"),
        ),
        formulas=(
            "V = π·h²·(3·R − h)/3, R = D/2",
            "V_t = (4/3)·π·R³, f = V/V_t",
            "A_w = 2·π·R·h",
        ),
        assumptions=("A true sphere of the inside diameter; the level is measured from the lowest point inside.",),
        limitations=("No nozzles, internals or support legs.",),
        sources=(GEOMETRY,),
        formula=_formula,
    )
)
