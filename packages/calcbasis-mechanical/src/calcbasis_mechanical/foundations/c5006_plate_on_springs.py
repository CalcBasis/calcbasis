"""mechanical/C-5006 — Column on a round or endless slab on springs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import not_negative, positive
from ._round_plate import SPRING_THEORY, SpringPlate

CALC_ID = "mechanical/C-5006"
SCOPE = "Theory of thin plates on springs. It is not tied to one code. Regional codes may set other rules."


def _formula(v, ctx):
    c, nu = v["column_radius"], v["poisson_ratio"]
    stiffness = v["elastic_modulus"] * 1e6 * (v["thickness"] / 1000.0) ** 3 / (12.0 * (1.0 - nu * nu))
    springs = v["subgrade_modulus"] * 1000.0
    length = (stiffness / springs) ** 0.25
    whole = v["radius"]
    if whole is not None and whole <= c:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the slab is not larger than the column.",
            hint="radius belongs to the slab, column_radius to the loaded circle.",
        )
    if c > 5.0 * length:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load covers more than 5 stiffness radii of {length:.4g} m.",
            hint="Such a wide load presses the ground almost evenly.",
        )
    edge = 12.0 if whole is None else min(whole / length, 12.0)
    if edge <= c / length:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load reaches the limit of the solution.",
            hint="Use an even load without bending.",
        )
    plate = SpringPlate(edge, c / length, nu)
    pressure = v["column_load"] / (math.pi * c * c)
    size = pressure * length * length
    w0, m0, _ = plate.state(0.0)
    result = {
        "stiffness_radius": length,
        "settlement": 1000.0 * w0 * pressure / springs,
        "ground_pressure": w0 * pressure,
        "centre_moment": m0 * size,
    }
    if whole is not None and whole / length <= 12.0:
        we, _, te = plate.state(edge)
        result |= {"edge_settlement": 1000.0 * we * pressure / springs, "edge_hoop_moment": te * size}
        if we < 0.0:
            ctx.warn(
                "edge_lifts",
                "The edge would rise off the springs. The weight of the slab and of the fill must hold it down.",
            )
    if v["place"] is not None:
        x = v["place"] / length
        if whole is not None and v["place"] > whole * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: place lies outside the slab.",
                hint="Give a radius from the middle of the column.",
            )
        if x > edge:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: beyond 12 stiffness radii nothing is left of the load.",
                hint="Choose a closer place.",
            )
        w, radial, hoop = plate.state(x)
        result |= {"place_pressure": w * pressure, "radial_moment": radial * size, "hoop_moment": hoop * size}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column on a round or endless slab on springs",
        version="1.0.0",
        summary="Settlement, ground pressure and moments of an endless slab or a round slab with a free edge on springs below a column load, from the theory of thin plates.",
        keywords=(
            "slab on soil sinks below a column",
            "地基上的板 柱子下面沉多少",
            "板在柱子下面会沉多少",
            "plate on elastic foundation",
            "Winkler",
            "subgrade reaction",
            "slab on grade",
            "concentrated load",
            "radius of relative stiffness",
            "Westergaard",
            "raft",
            "弹性地基板",
            "文克勒地基",
            "集中荷载",
            "圆形板",
            "相对刚度半径",
            "基床系数",
            "筏板内力",
        ),
        inputs=(
            positive("column_load", "Load of the column.", "kN", "N"),
            positive(
                "column_radius",
                "Radius of the circle on which the load acts. For a square column take the circle of the same area.",
                "m",
                "c",
            ),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("elastic_modulus", "Elastic modulus of the concrete.", "GPa", "E"),
            positive(
                "subgrade_modulus", "Modulus of subgrade reaction of the ground (C-5001 to C-5003).", "MN/m**3", "k"
            ),
            positive(
                "radius",
                "Radius of a round slab with the column in its middle. Without it the slab has no end.",
                "m",
                "a",
                False,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the slab.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="concrete (GB/T 50010, 4.1.8)",
                hard_min=0.0,
                hard_max=0.5,
            ),
            not_negative(
                "place", "Distance from the middle of the column at which the results are wanted.", "m", "r", False
            ),
        ),
        outputs=(
            Output("stiffness_radius", "Radius of relative stiffness.", "m", "l"),
            Output("settlement", "Settlement in the middle.", "mm", "w_0"),
            Output("ground_pressure", "Ground pressure in the middle.", "kPa", "p_0"),
            Output("centre_moment", "Moment in the middle in every direction, per metre.", "kN*m/m", "M_0"),
            Output("edge_settlement", "Settlement of the edge of a round slab.", "mm", "w_a"),
            Output("edge_hoop_moment", "Hoop moment at this edge per metre.", "kN*m/m", "M_ta"),
            Output("place_pressure", "Ground pressure at the given place.", "kPa", "p_r"),
            Output("radial_moment", "Radial moment there per metre.", "kN*m/m", "M_r"),
            Output("hoop_moment", "Hoop moment there per metre.", "kN*m/m", "M_t"),
        ),
        formulas=(
            "D = E·h³/(12·(1 − ν²)), l = (D/k)^(1/4)",
            "D·∇⁴w + k·w = N/(π·c²) for r ≤ c, 0 outside",
            "w = A_1·ber(r/l) + A_2·bei(r/l) + A_3·ker(r/l) + A_4·kei(r/l) outside",
            "M_r = −D·(w'' + ν·w'/r), M_t = −D·(ν·w'' + w'/r)",
            "edge r = a: M_r = 0 and no shear",
            "p = k·w",
        ),
        assumptions=(
            "The slab is thin, elastic and has the same thickness everywhere.",
            "The ground acts as separate springs that can also pull.",
            "The load is even on the circle.",
        ),
        limitations=(
            SCOPE,
            "Add the results of several columns for a large slab. Within about 4 stiffness radii they matter.",
            "Close to the column a thick slab bends less than a thin one. The moment in the middle is on the safe side there.",
            "A column near an edge or a corner gives larger moments. This solution does not cover it.",
        ),
        sources=(SPRING_THEORY,),
        related=(
            "mechanical/C-8606",
            "mechanical/C-4608",
            "mechanical/C-5004",
            "mechanical/C-5001",
        ),
        formula=_formula,
    )
)
