"""mechanical/C-4603 — Punching and outline of a round or ring footing (GB 50051)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50051, gb50135, positive, punching_depth_factor
from ._round_slab import EVEN, LOADS, OUTER, WALL_IN, WALL_OUT, net_pressure, radii

CALC_ID = "mechanical/C-4603"
SCOPE = "Follows GB 50051-2013, 12.4.1 to 12.4.4, for a slab below one ring-shaped wall."


def _formula(v, ctx):
    hole = v["inner_radius"]
    r1, r2, r3, rz = radii(v, hole, CALC_ID)
    p, _ = net_pressure(v, hole, CALC_ID)
    h, h0 = v["height"] / 1000.0, v["effective_depth"] / 1000.0
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="effective_depth is the height less cover and half a bar.",
        )
    if hole == 0.0 and v["inner_edge_height"] is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a slab without a hole has no inner_edge_height.",
            hint="Give inner_radius for a ring.",
        )
    beta = punching_depth_factor(v["height"])
    unit = 0.35 * beta * v["tensile_strength"] * 1000.0 * h0
    far, near = r2 + h0, r3 - h0
    outer = math.pi * p * max(r1**2 - far**2, 0.0)
    inner = math.pi * p * (near**2 - hole**2) if near > hole else 0.0
    outer_most = unit * 2.0 * math.pi * (r2 + far)
    inner_most = unit * 2.0 * math.pi * (r3 + max(near, 0.0))
    ratio = r1 / rz
    shape = max(-3.9 * ratio**3 + 12.9 * ratio**2 - 15.3 * ratio + 7.3, 0.0)
    overhang = (r1 - r2) / 2.2
    least = max(overhang, (r3 - hole) / 3.0 if hole else r3 / 4.0)
    use = 100.0 * max(outer / outer_most, inner / inner_most)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("punching_exceeded", f"The punching force uses {use:.4g} % of the capacity: make the slab thicker.")
    if h < least * (1.0 - 1e-9):
        ctx.warn(
            "slab_too_thin", f"The outline should have a slab of at least {least * 1000.0:.4g} mm at the wall (12.4.1)."
        )
    edges = [x for x in (v["edge_height"], v["inner_edge_height"]) if x is not None]
    if edges and min(edges) < v["height"] / 2.0 * (1.0 - 1e-9):
        ctx.warn(
            "edge_too_thin",
            f"The edges should be at least half as thick as the slab at the wall: {v['height'] / 2.0:.4g} mm.",
        )
    if not hole and ratio > 1.8 * (1.0 + 1e-9):
        ctx.warn("wide_overhang", f"r_1/r_z is {ratio:.3g}. About 1.5 is a good shape, and above 1.8 is not advised.")
    return {
        "utilization": use,
        "outer_utilization": 100.0 * outer / outer_most,
        "inner_utilization": 100.0 * inner / inner_most,
        "outer_force": outer,
        "outer_capacity": outer_most,
        "inner_force": inner,
        "inner_capacity": inner_most,
        "pressure": p,
        "depth_factor": beta,
        "radius_ratio": ratio,
        "needed_height": least * 1000.0,
        **({"good_inner_radius": shape * rz, "shape_factor": shape} if hole else {"good_outer_radius": 1.5 * rz}),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching and outline of a round or ring footing (GB 50051)",
        version="1.0.0",
        summary="Punching outside and inside the wall of a round or ring-shaped footing, and the sizes that its slab should have, to GB 50051-2013, 12.4.1 to 12.4.4, and GB 50135-2019, 7.3.3.",
        keywords=(
            "round footing punching",
            "ring footing punching",
            "chimney foundation",
            "slab thickness",
            "圆形基础冲切",
            "环形基础冲切",
            "外形尺寸",
            "底板厚度",
            "烟囱基础",
            "GB 50051",
        ),
        inputs=(
            OUTER,
            WALL_OUT,
            WALL_IN,
            Param(
                "inner_radius",
                "Radius of the hole of a ring. Zero for a round slab.",
                unit="m",
                symbol="r_4",
                default=0.0,
                default_reason="a round slab without a hole",
                hard_min=0.0,
            ),
            *LOADS,
            positive("height", "Thickness of the slab at the wall.", "mm", "h"),
            positive("effective_depth", "Effective depth of the slab at the wall.", "mm", "h_0"),
            positive("tensile_strength", "Design tensile strength of the concrete, at its temperature.", "MPa", "f_tt"),
            positive("edge_height", "Thickness of the slab at its outer edge, to check it.", "mm", "h_1", False),
            positive("inner_edge_height", "Thickness of a ring at its inner edge, to check it.", "mm", "h_2", False),
        ),
        outputs=(
            Output("utilization", "Larger one of both utilizations.", "percent", "η"),
            Output("outer_utilization", "Punching force over the capacity outside the wall.", "percent", "η_o"),
            Output("inner_utilization", "Punching force over the capacity inside the wall.", "percent", "η_i"),
            Output("outer_force", "Pressure on the slab outside the cone around the wall.", "kN", "F_o"),
            Output("outer_capacity", "Punching capacity outside the wall.", "kN", "R_o"),
            Output("inner_force", "Pressure on the slab inside the cone within the wall.", "kN", "F_i"),
            Output("inner_capacity", "Punching capacity inside the wall.", "kN", "R_i"),
            Output("pressure", "Even net pressure that the slab is calculated for.", "kPa", "p"),
            Output("depth_factor", "Factor for thick slabs.", "1", "β_h"),
            Output("radius_ratio", "Outer radius over the mean radius of the wall.", "1", "r_1/r_z"),
            Output("needed_height", "Smallest thickness at the wall for a good outline.", "mm", "h_min"),
            Output("good_inner_radius", "Radius of the hole that fits this outer radius.", "m", "r_4o"),
            Output("shape_factor", "That radius over the mean radius of the wall.", "1", "β"),
            Output("good_outer_radius", "Outer radius of a round slab with a good shape.", "m", "r_1o"),
        ),
        formulas=(
            "p = N/A + M·(r_1 + r_2)/(2·I), or p_n",
            "F_o = p·π·(r_1² − (r_2 + h_0)²)",
            "F_i = p·π·((r_3 − h_0)² − r_4²)",
            "R_o = 0.35·β_h·f_tt·2·π·(2·r_2 + h_0)·h_0",
            "R_i = 0.35·β_h·f_tt·2·π·(2·r_3 − h_0)·h_0",
            "β_h = 1 for h ≤ 800 mm, 0.9 for h ≥ 2000 mm, linear between",
            "η = max(F_o/R_o, F_i/R_i)",
            "ring: h_min = max((r_1 − r_2)/2.2, (r_3 − r_4)/3), r_4o = β·r_z",
            "round: h_min = max((r_1 − r_2)/2.2, r_3/4), r_1o = 1.5·r_z",
            "β = −3.9·(r_1/r_z)³ + 12.9·(r_1/r_z)² − 15.3·r_1/r_z + 7.3 ≥ 0",
            "h_1 ≥ h/2, h_2 ≥ h/2",
        ),
        assumptions=(
            EVEN,
            "The cones run at 45° from the wall to the bars.",
        ),
        limitations=(
            SCOPE,
            "The curve for β drops to zero at r_1/r_z of about 1.56; beyond that a hole is not advised.",
            "The code draws β as a curve and also gives the formula; near r_1/r_z = 1.5 the formula lies up to 0.08 below the curve.",
            "Bending is in mechanical/C-4601 and mechanical/C-4602.",
        ),
        sources=(
            gb50051("12.4.1 to 12.4.4", "Outline, pressure and punching."),
            gb50135("7.3.3 and 7.3.5", "The same outline and pressure for towers."),
        ),
        related=(
            "mechanical/C-4601",
            "mechanical/C-4602",
            "mechanical/C-4101",
        ),
        formula=_formula,
    )
)
