"""mechanical/V-1013 — liquid volume in a partly filled vertical vessel, and the level for a volume."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Param, Source, register

from .v1011_head_geometry import (
    CROWN_RADIUS,
    HALF_APEX_ANGLE,
    HEAD_DEPTH,
    INSIDE_DIAMETER,
    KNUCKLE_RADIUS,
    SHAPES,
    make_head,
)
from .v1012_horizontal_vessel_volume import (
    LIQUID_LEVEL,
    LIQUID_VOLUME,
    OUTPUTS,
    TANGENT_LENGTH,
    finish,
    level_or_volume,
)

CALC_ID = "mechanical/V-1013"

GEOMETRY = Source(
    title="Geometry of a partly filled vertical cylinder with dished or conical heads (spherical zone, "
    "spheroid, torus segment, cone frustum)",
    license_status="public_domain",
    note="The volume below a horizontal plane is the integral of the circular cross-section π·ρ² over the "
    "height; closed forms for each head shape. On 2026-12-16 the results were compared with the open-source "
    "fluids library (C. Bell, MIT licence), functions V_vertical_ellipsoidal, V_vertical_torispherical and "
    "V_vertical_conical; they agree to rounding.",
    url="https://github.com/CalebBell/fluids",
)


def _formula(v, ctx):
    bottom = make_head(v["bottom_head"], v, CALC_ID)
    top = make_head(v["top_head"], {**v, "small_diameter": None}, CALC_ID)
    r0, length = bottom.r0, v["tangent_length"]
    height = bottom.depth + length + top.depth
    if height <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a vessel with two flat heads needs a tangent length above zero.",
            hint="Give the height of the cylindrical shell.",
        )
    level, volume = level_or_volume(v, CALC_ID)

    def volume_at(z: float) -> float:
        # Bottom head: its apex is at z = 0, its tangent plane at z = bottom.depth.
        total = bottom.volume - bottom.volume_between(bottom.depth - z)
        if z > bottom.depth:
            total += math.pi * r0 * r0 * min(z - bottom.depth, length)
        if z > bottom.depth + length:
            total += top.volume_between(z - bottom.depth - length)
        return total

    return finish(volume_at, level, volume, height, CALC_ID)


register(
    Calculation(
        id=CALC_ID,
        name="Vertical vessel partial volume and level",
        version="1.0.0",
        summary=(
            "Liquid volume in a vertical cylindrical vessel filled to a given level, or the level for a given "
            "volume, with a flat, hemispherical, ellipsoidal, torispherical or conical bottom and top head; "
            "also the full volume and the fill fraction."
        ),
        keywords=(
            "vertical tank volume",
            "partial volume",
            "liquid level to volume",
            "vertical vessel capacity",
            "conical bottom tank",
            "dished bottom volume",
            "立式容器充装体积",
            "立罐液位体积",
            "锥底罐容积",
            "液位换算",
        ),
        inputs=(
            INSIDE_DIAMETER,
            TANGENT_LENGTH,
            Param("bottom_head", "Shape of the bottom head.", kind="choice", choices=SHAPES),
            Param(
                "top_head", "Shape of the top head; flat also stands for an open top.", kind="choice", choices=SHAPES
            ),
            HEAD_DEPTH,
            CROWN_RADIUS,
            KNUCKLE_RADIUS,
            HALF_APEX_ANGLE,
            Param(
                "small_diameter",
                "Conical bottom: inside diameter of the outlet at the small end. Optional: left out, the cone "
                "runs to its apex. A conical top always runs to its apex.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
            ),
            LIQUID_LEVEL,
            LIQUID_VOLUME,
        ),
        outputs=OUTPUTS,
        formulas=(
            "V(z) = π·R²·z²·(3·a − z)/(3·a²)   (ellipsoidal bottom of depth a, z ≤ a; hemispherical with a = R)",
            "V(z) = π·z·(R_d² + R_d·ρ + ρ²)/3, ρ = R_d + z·tan α   (conical bottom, R_d = d/2)",
            "V = V_bottom + π·R²·(z − a)   (level in the shell, R = D/2)",
            "V = V_bottom + π·R²·L_t + V_top(z − a − L_t), f = V/V_t",
        ),
        assumptions=(
            "The vessel axis is vertical. The head dimensions given apply to both heads where they have that shape.",
            "Inside dimensions; the liquid level is measured from the lowest point inside the bottom head "
            "(for a truncated cone, from its small end).",
        ),
        limitations=(
            "No internals, nozzles, outlet pipes or skirt.",
            "Two heads of the same shape but different dimensions need two runs of mechanical/V-1011.",
        ),
        sources=(GEOMETRY,),
        related=("mechanical/V-1012", "mechanical/V-1011", "mechanical/P-331"),
        formula=_formula,
    )
)
