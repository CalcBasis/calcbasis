"""mechanical/R-3603 — Floor as a beam in its own plane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    statics,
)

CALC_ID = "mechanical/R-3603"


def _formula(v, ctx):
    load, span, deep = v["load"], v["span"], v["depth"]
    arm = v["chord_distance"] if v["chord_distance"] is not None else 0.9 * deep
    if arm > deep:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: chord_distance is above depth.",
            hint="It is the distance between the bars at the two edges of the floor.",
        )
    if v["ends"] == "simple":
        moment, support = load * span**2 / 8.0, 0.0
    else:
        moment, support = load * span**2 / 24.0, load * span**2 / 12.0
    reaction = load * span / 2.0
    wall = v["wall_length"]
    if wall > deep:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: wall_length is above depth.",
            hint="Enter the part of the wall that touches the floor.",
        )
    largest = max(moment, support)
    chord = largest / arm
    flow = reaction / deep
    fy = STEEL[v["steel"]][1]
    drag = reaction * (1.0 - wall / deep)
    if v["wall_place"] == "middle":
        drag /= 2.0
    stress = flow / v["thickness"]
    if span / deep > 4.0:
        ctx.warn(
            "soft_floor",
            "The floor is long and narrow. It bends in its plane, and the walls no longer share the load by their stiffness alone.",
        )
    return {
        "span_moment": moment,
        "support_moment": support,
        "reaction": reaction,
        "chord_force": chord,
        "chord_steel": 1000.0 * chord / fy,
        "shear_flow": flow,
        "shear_stress": stress,
        "stress_ratio": 100.0 * stress / CONCRETE[v["concrete"]][1],
        "wall_flow": reaction / wall,
        "collector_force": drag,
        "collector_steel": 1000.0 * drag / fy,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Floor as a beam in its own plane",
        version="1.0.0",
        summary="Bending moment, chord force and shear flow of a floor that carries wind or earthquake loads to walls, and the force in the collector beside a short wall.",
        keywords=(
            "diaphragm",
            "floor in-plane bending",
            "chord force",
            "shear flow",
            "collector",
            "drag strut",
            "楼板平面内",
            "横隔板",
            "弦杆力",
            "剪力流",
            "集力构件",
        ),
        inputs=(
            positive("load", "Design load in the plane of the floor, along its span.", "kN/m", "w"),
            positive("span", "Distance between the walls.", "m", "L"),
            Param(
                "ends",
                "simple: the floor ends at both walls. fixed: it runs on over both walls with the same span and load.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="the safe choice for the span",
            ),
            positive("depth", "Depth of the floor in the direction of the load.", "m", "B"),
            positive(
                "chord_distance",
                "Distance between the bars at the two edges. Left out: 0.9 times the depth.",
                "m",
                "z",
                False,
            ),
            positive("thickness", "Thickness of the slab.", "mm", "t"),
            positive("wall_length", "Length of the wall that takes the load from the floor.", "m", "l_w"),
            Param(
                "wall_place",
                "end: the wall starts at one edge of the floor. middle: it stands in the middle of the depth.",
                kind="choice",
                choices=("end", "middle"),
                default="end",
                default_reason="the larger collector force",
            ),
            CONCRETE_GRADE,
            BARS,
        ),
        outputs=(
            Output("chord_force", "Pull or push in the edge of the floor.", "kN", "T"),
            Output("chord_steel", "Bars for this pull.", "mm**2", "A_T"),
            Output("span_moment", "Moment in the middle of the span, in the plane.", "kN*m", "M"),
            Output("support_moment", "Moment over the wall, in the plane.", "kN*m", "M_s"),
            Output("reaction", "Force that one end of the floor hands to the wall.", "kN", "R"),
            Output("shear_flow", "Shear flow across the depth of the floor.", "kN/m", "v"),
            Output("shear_stress", "Mean shear stress in the slab.", "MPa", "τ"),
            Output("stress_ratio", "Shear stress over the tension strength of the concrete.", "percent", "r_τ"),
            Output("wall_flow", "Shear flow between floor and wall without a collector.", "kN/m", "v_w"),
            Output("collector_force", "Largest pull in the collector beside the wall.", "kN", "N_c"),
            Output("collector_steel", "Bars for the collector.", "mm**2", "A_c"),
        ),
        formulas=(
            "simple: M = w·L²/8, M_s = 0",
            "fixed: M = w·L²/24, M_s = w·L²/12",
            "R = w·L/2",
            "T = max(M, M_s)/z, z = 0.9·B if not given, A_T = 1000·T/f_y",
            "v = R/B, τ = v/t, r_τ = τ/f_t",
            "v_w = R/l_w",
            "end: N_c = R·(1 − l_w/B), middle: N_c = R·(1 − l_w/B)/2",
            "A_c = 1000·N_c/f_y",
        ),
        assumptions=(
            "The floor is a beam that lies flat. The bars at its edges carry the bending, and the slab carries the shear evenly.",
            "The collector takes up the shear flow evenly along the free part of the depth.",
        ),
        limitations=(
            "Statics only. The code of your country gives load factors, seismic factors for collectors and limits of the shear stress.",
            "For a floor without large openings. Beside an opening the chords need extra bars.",
            "The grades of the bars and the concrete are Chinese. For other grades divide the forces by your own strength.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-3602",
            "mechanical/R-5301",
            "mechanical/R-5308",
        ),
        formula=_formula,
    )
)
