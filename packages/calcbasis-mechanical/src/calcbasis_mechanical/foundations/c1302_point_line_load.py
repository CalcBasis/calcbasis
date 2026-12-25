"""mechanical/C-1302 — Stress in the ground from a point load or a line load (Boussinesq)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import is8009, positive, zero

CALC_ID = "mechanical/C-1302"


def _formula(v, ctx):
    point, line, z, r = v["point_load"], v["line_load"], v["depth"], v["distance"]
    if (point is None) == (line is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give point_load or line_load, one of the two.",
            hint="point_load is a force in kN; line_load is a force per metre in kN/m.",
        )
    cosine = z / math.hypot(z, r)
    if line is None:
        axis = 3.0 / (2.0 * math.pi)
        factor, base = axis * cosine**5, point / z**2
    else:
        axis = 2.0 / math.pi
        factor, base = axis * cosine**4, line / z
    return {
        "stress": factor * base,
        "stress_factor": factor,
        "stress_below_load": axis * base,
        "share_of_axis": 100.0 * factor / axis,
        "angle": math.degrees(math.acos(cosine)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stress in the ground from a point load or a line load (Boussinesq)",
        version="1.0.0",
        summary="Vertical stress at a depth and a sideways distance from one concentrated load or a long line load on elastic ground.",
        keywords=(
            "Boussinesq",
            "point load",
            "line load",
            "stress increase",
            "附加应力",
            "集中力",
            "线荷载",
            "布辛奈斯克",
            "弹性半空间",
        ),
        inputs=(
            positive("point_load", "Concentrated vertical load.", "kN", "P", False),
            positive("line_load", "Vertical load per metre of a long line.", "kN/m", "p_l", False),
            positive("depth", "Depth of the point below the load.", "m", "z"),
            zero(
                "distance", "Horizontal distance of the point from the load.", "m", "r", "point straight below the load"
            ),
        ),
        outputs=(
            Output("stress", "Vertical stress at the point.", "kPa", "σ_z"),
            Output("stress_factor", "Factor in the formula.", "1", "K"),
            Output("stress_below_load", "Vertical stress at the same depth below the load.", "kPa", "σ_0"),
            Output("share_of_axis", "Stress over the stress below the load.", "percent", "η"),
            Output("angle", "Angle between the vertical and the line from the load to the point.", "deg", "ψ"),
        ),
        formulas=(
            "cos ψ = z/√(z² + r²)",
            "point: K = 3/(2π)·cos⁵ψ, σ_z = K·P/z²",
            "line: K = 2/π·cos⁴ψ, σ_z = K·p_l/z",
            "σ_0: the same with ψ = 0",
        ),
        assumptions=(
            "The ground is elastic, uniform and reaches far down and sideways.",
            "The load stands on the surface.",
        ),
        limitations=(
            SCOPE,
            "Close to the load the stress grows without limit. Treat a footing as a point only at depths above about three times its width.",
            "Weight of the soil is not included.",
        ),
        sources=(
            is8009(
                "Appendix B, B-1.2",
                "Stress below a concentrated load; the line load is its integral along a straight line.",
            ),
        ),
        related=(
            "mechanical/C-1303",
            "mechanical/C-1308",
        ),
        formula=_formula,
    )
)
