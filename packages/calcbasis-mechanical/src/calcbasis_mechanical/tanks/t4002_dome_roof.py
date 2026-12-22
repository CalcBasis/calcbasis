"""mechanical/T-4002 — self-supporting dome or umbrella roof of a storage tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import DIAMETER, OTHER_EDITIONS, positive
from ._roof import LOADS, OUTPUTS, solve, source

CALC_ID = "mechanical/T-4002"


def _formula(v, ctx):
    d, radius = v["diameter"], v["roof_radius"]
    if radius > 1.2 * d * (1.0 + 1e-9) or radius <= d / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the roof radius has to be 0.8 to 1.2 times the diameter, here it is {radius / d:.3g} times.",
            hint=f"Choose a radius between {0.8 * d:.4g} m and {1.2 * d:.4g} m.",
        )
    if radius < 0.8 * d * (1.0 - 1e-9):
        ctx.warn("small_radius", "A radius below 0.8 times the diameter needs the agreement of the purchaser.")
    edge = math.asin(d / (2.0 * radius))
    rise = radius * (1.0 - math.cos(edge))
    area = 2.0 * math.pi * radius * rise
    result = solve(CALC_ID, v, ctx, (radius / 2.4, radius / 2.7), area / (math.pi * d**2 / 4.0), 1.5, edge)
    result.update(roof_rise=rise, roof_area=area, edge_angle=math.degrees(edge), radius_ratio=radius / d)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 self-supporting dome or umbrella roof",
        version="1.0.0",
        summary=(
            "Plate thickness of a dome or umbrella roof that stands on the shell alone, for live load, balanced and unbalanced snow "
            "and vacuum, and the area needed at the roof-to-shell joint."
        ),
        keywords=(
            "self-supporting dome roof",
            "umbrella roof",
            "dome roof thickness",
            "spherical tank roof",
            "roof radius",
            "自支承拱顶",
            "伞形顶",
            "拱顶厚度",
            "拱顶储罐",
            "罐顶曲率半径",
        ),
        inputs=(DIAMETER, positive("roof_radius", "Radius of curvature of the roof.", "m", "r_r"), *LOADS),
        outputs=(
            *OUTPUTS,
            Output("roof_rise", "Height of the dome.", "m", "h"),
            Output("roof_area", "Area of the roof plates.", "m**2", "A_r"),
            Output("edge_angle", "Slope of the roof at the shell.", "deg", "θ"),
            Output("radius_ratio", "Radius of the roof over the diameter.", "1", "r_r/D"),
        ),
        formulas=(
            "t_T = r_r/2.4·√(T/2.2) + CA, t_U = r_r/2.7·√(U/2.2) + CA, r_r in m, T and U in kPa, t in mm",
            "t_req = max(t_T, t_U, 5 mm), thickness without CA at most 13 mm",
            "T = max(D_L + X + 0.4·P_e, D_L + P_e + 0.4·X), X = max(L_r, S_b)",
            "U = max(D_L + S_u + 0.4·P_e, D_L + P_e + 0.4·S_u), S_u = 1.5·S_b",
            "D_L = D_a + D_p, D_p = 4·ρ·g·t·A_r/(π·D²) with t = t_n, or t_req if t_n is not given",
            "A_req = max(T, U)·D²/(8·F_a·tan θ), sin θ = D/(2·r_r)",
            "h = r_r·(1 − cos θ), A_r = 2·π·r_r·h, η = t_req/t_n",
        ),
        assumptions=(
            "Smooth unstiffened plates, carried only by the shell. The weight of the plates is spread evenly over the plan area.",
            "An umbrella roof is treated as the dome with the same radius.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The area that takes part at the joint has to be found with Figure F-2 of the standard.",
            "Point loads, wind uplift and internal pressure are not included.",
        ),
        sources=(source("5.10.6", "Limits of the radius, plate thickness in SI units"),),
        related=("mechanical/T-4001", "mechanical/T-2003", "mechanical/T-1004"),
        formula=_formula,
    )
)
