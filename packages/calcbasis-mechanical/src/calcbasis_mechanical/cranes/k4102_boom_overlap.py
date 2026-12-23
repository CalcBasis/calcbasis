"""mechanical/K-4102 — pad loads in the overlap of a telescopic boom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4102"


def _formula(v, ctx):
    overlap, reach = v["overlap"], v["outer_length"]

    def pads(tip: float, moment: float, own: float) -> tuple[float, float, float]:
        bending = tip * reach + moment + own * v["section_centre"]
        rear = bending / overlap
        return tip + own + rear, rear, bending

    front, rear, moment = pads(v["tip_force"], v["tip_moment"], v["section_weight"])
    front_side, rear_side, side_moment = pads(v["side_force"], v["side_moment"], 0.0)
    if v["torsion"] > 0.0 and v["pad_spacing"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: torsion needs pad_spacing.",
            hint="Enter the distance between the two front pads across the boom.",
        )
    spread = v["torsion"] / v["pad_spacing"] if v["torsion"] > 0.0 else 0.0
    if overlap < 0.1 * reach:
        ctx.warn(
            "short_overlap", "The overlap is shorter than a tenth of the free length. The pad loads get very large."
        )
    result = {
        "front_pad_force": front,
        "rear_pad_force": rear,
        "pad_moment": moment,
        "front_side_force": front_side,
        "rear_side_force": rear_side,
        "side_pad_moment": side_moment,
        "largest_pad": front / 2.0 + spread,
        "resultant": math.hypot(front, front_side),
    }
    if v["pad_area"] is not None:
        result["pad_pressure"] = 10.0 * result["largest_pad"] / v["pad_area"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Telescopic boom overlap: wear pad loads",
        version="1.0.0",
        summary="Loads on the front and rear wear pads where one section of a telescopic boom slides in the next, from the forces at the outer end, the weight of the inner section, side load and torsion, with the pad pressure.",
        keywords=(
            "telescopic boom pad load",
            "boom overlap reaction",
            "wear pad force telescopic crane",
            "slide pad pressure boom",
            "伸缩臂 滑块 反力",
            "臂节 搭接长度",
            "滑块 压力",
        ),
        inputs=(
            positive("overlap", "Distance between the front and the rear pads.", "m", "e"),
            positive("outer_length", "From the front pads to the outer end of this section.", "m", "b"),
            positive("tip_force", "Force across the boom at the outer end, with the sections further out.", "kN", "F"),
            optional_zero("tip_moment", "Moment at the outer end that turns the same way.", "kN*m", "M_0", "none"),
            optional_zero(
                "section_weight", "Part of the weight of this section across the boom.", "kN", "G", "not counted"
            ),
            optional_zero(
                "section_centre", "Centre of this section, outside of the front pads.", "m", "x_g", "at the front pads"
            ),
            optional_zero("side_force", "Side force at the outer end.", "kN", "F_s", "none"),
            optional_zero("side_moment", "Side moment at the outer end.", "kN*m", "M_s", "none"),
            optional_zero("torsion", "Torsion between the two sections, taken by the front pads.", "kN*m", "T", "none"),
            positive("pad_spacing", "Distance between the two front pads across the boom.", "m", "s", required=False),
            positive("pad_area", "Contact area of one front pad.", "cm**2", "A_p", required=False),
        ),
        outputs=(
            Output("front_pad_force", "Force on the front pads together.", "kN", "R_1"),
            Output("rear_pad_force", "Force on the rear pads together, in the other direction.", "kN", "R_2"),
            Output("pad_moment", "Moment in the inner section at the front pads.", "kN*m", "M_1"),
            Output("front_side_force", "Side force on the front pads.", "kN", "R_1s"),
            Output("rear_side_force", "Side force on the rear pads.", "kN", "R_2s"),
            Output("side_pad_moment", "Side moment in the inner section at the front pads.", "kN*m", "M_1s"),
            Output("largest_pad", "Larger force of the two front pads, with torsion.", "kN", "R_p"),
            Output("resultant", "Front pad force from both directions.", "kN", "R_r"),
            Output("pad_pressure", "Mean pressure on this pad.", "MPa", "p"),
        ),
        formulas=(
            "M_1 = F·b + M_0 + G·x_g",
            "R_2 = M_1/e, R_1 = F + G + R_2",
            "M_1s = F_s·b + M_s, R_2s = M_1s/e, R_1s = F_s + R_2s",
            "R_p = R_1/2 + T/s",
            "R_r = √(R_1² + R_1s²), p = R_p/A_p",
        ),
        assumptions=(
            "The inner section rests on two lines of pads, one at the front end of the outer section and one at its own rear end.",
            "Two front pads share the force evenly before torsion is added.",
        ),
        limitations=(
            "The axial force runs through the cylinder, the ropes or the lock pins and is not part of this page.",
            "The boom bends, so the pads touch at an edge and the peak pressure is higher than the mean.",
            "The plates around the pads bend locally. Check them with a finer model.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4109", "mechanical/K-3007"),
        formula=_formula,
    )
)
