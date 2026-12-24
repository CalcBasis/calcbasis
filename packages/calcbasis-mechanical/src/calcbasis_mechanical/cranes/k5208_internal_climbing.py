"""mechanical/K-5208 — tower crane that climbs inside a building."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5208"


def _formula(v, ctx):
    gap, width, span = v["frame_distance"], v["mast_width"], v["beam_span"]
    if width >= span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the support beams are shorter than the mast is wide.",
            hint="The beam span is the distance between the two walls or slab edges.",
        )
    low = v["mast_moment"] / gap
    high = low + v["side_force"]
    twist = v["torque"] / (2.0 * width)
    leg = v["vertical_force"] / 4.0
    result = {
        "upper_force": high,
        "lower_force": low,
        "upper_roller": high / 2.0 + twist,
        "lower_roller": low / 2.0 + twist,
        "leg_load": leg,
        "beam_reaction": leg,
        "beam_moment": leg * (span - width) / 2.0,
        "beam_shear": leg,
    }
    if v["beam_modulus"] is not None:
        result["beam_stress"] = result["beam_moment"] * 1000.0 / v["beam_modulus"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane climbing inside a building",
        version="1.0.0",
        summary="Side forces of the two climbing frames of a tower crane inside a building shaft, the loads of their guides, and the load, moment and stress of the two support beams.",
        keywords=(
            "internal climbing tower crane reactions",
            "climbing frame horizontal force shaft",
            "tower crane inside core support beam",
            "内爬式塔机 支承梁",
            "内爬塔吊 爬升框 水平力",
            "塔机 电梯井 内爬 夹紧力",
        ),
        inputs=(
            positive("vertical_force", "Weight of crane and load.", "kN", "V"),
            positive("mast_moment", "Moment of the crane at the upper frame.", "kN*m", "M"),
            optional_zero(
                "side_force", "Horizontal force of wind and slewing above the upper frame.", "kN", "H", "no wind"
            ),
            optional_zero("torque", "Torque from slewing.", "kN*m", "T", "left out"),
            positive("frame_distance", "Height between the two climbing frames.", "m", "a"),
            positive("mast_width", "Width of the mast between its leg axes.", "m", "b"),
            positive("beam_span", "Span of the two support beams.", "m", "l"),
            positive("beam_modulus", "Section modulus of one support beam.", "cm**3", "W", required=False),
        ),
        outputs=(
            Output("upper_force", "Side force of the upper frame on the building.", "kN", "F_o"),
            Output("lower_force", "Side force of the lower frame, the other way.", "kN", "F_u"),
            Output("upper_roller", "Load of one guide of the upper frame.", "kN", "P_o"),
            Output("lower_roller", "Load of one guide of the lower frame.", "kN", "P_u"),
            Output("leg_load", "Vertical load of one mast leg on its beam.", "kN", "R"),
            Output("beam_reaction", "Vertical load at each end of a support beam.", "kN", "R_b"),
            Output("beam_moment", "Largest moment in a support beam.", "kN*m", "M_b"),
            Output("beam_shear", "Largest shear force in it.", "kN", "Q_b"),
            Output("beam_stress", "Bending stress.", "MPa", "σ"),
        ),
        formulas=(
            "F_u = M/a, F_o = M/a + H",
            "P_o = F_o/2 + T/(2·b), P_u = F_u/2 + T/(2·b)",
            "R = V/4, R_b = Q_b = V/4",
            "M_b = V/4·(l − b)/2, σ = M_b/W",
        ),
        assumptions=(
            "The two frames take the moment as a pair of side forces, so the beams get only vertical load, shared evenly.",
            "Two guides press on one side of the mast. Both frames share the torque, and in each frame a pair of guides at the distance b holds its half.",
            "The mast stands in the middle of the two beams.",
        ),
        limitations=(
            "The side forces turn round with the jib. Walls and slabs must take them in every direction.",
            "The moment along a side of the mast can press more on one beam if the frames have play.",
            "Young concrete is weaker. Check the walls at the age they have when the crane climbs.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5201", "mechanical/K-5001", "mechanical/K-5210", "mechanical/K-1205"),
        formula=_formula,
    )
)
