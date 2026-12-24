"""mechanical/K-6003 — sliding outrigger beam of a mobile crane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6003"


def _formula(v, ctx):
    out, lap, load = v["reach"], v["overlap"], v["foot_load"]
    rear = load * out / lap
    front = load + rear
    root = load * out
    box = load * (out + v["box_length"])
    result = {
        "front_pad": front,
        "rear_pad": rear,
        "beam_moment": root,
        "beam_shear": max(load, rear),
        "box_moment": box,
        "gap_movement": v["play"] * out / lap,
    }
    if v["beam_modulus"] is not None:
        result["beam_stress"] = root * 1000.0 / v["beam_modulus"]
        if v["web_area"] is not None:
            shear = max(load, rear) * 10.0 / v["web_area"]
            result["shear_stress"] = shear
            result["equivalent_stress"] = math.hypot(result["beam_stress"], math.sqrt(3.0) * shear)
    if v["box_modulus"] is not None:
        result["box_stress"] = box * 1000.0 / v["box_modulus"]
    if v["pad_area"] is not None:
        result["pad_pressure"] = front * 10.0 / v["pad_area"]
    if v["beam_inertia"] is not None and v["elastic_modulus"] is not None:
        stiff = v["elastic_modulus"] * v["beam_inertia"] * 0.01
        result["bending_movement"] = load * out**2 * (out + lap) / (3.0 * stiff) * 1000.0
        result["foot_movement"] = result["bending_movement"] + result["gap_movement"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Outrigger beam of a mobile crane",
        version="1.0.0",
        summary="Loads on the pads where the sliding beam of an outrigger sits in its box, bending and shear of beam and box, and how far the foot moves up.",
        keywords=(
            "outrigger beam bending overlap",
            "sliding outrigger beam pad load",
            "mobile crane outrigger stress",
            "活动支腿 搭接 强度",
            "支腿 滑块 压力",
            "汽车起重机 活动支腿 弯曲应力",
        ),
        inputs=(
            positive("foot_load", "Load of the outrigger foot.", "kN", "R"),
            positive("reach", "Foot beyond the front pad.", "m", "c"),
            positive("overlap", "Distance between front and rear pad.", "m", "e"),
            optional_zero("box_length", "Front pad beyond the frame of the crane.", "m", "b", "pad at the frame"),
            optional_zero("play", "Play of the beam in the box, up and down.", "mm", "s", "no play"),
            positive("beam_modulus", "Section modulus of the sliding beam.", "cm**3", "W_1", required=False),
            positive("web_area", "Area of its webs.", "cm**2", "A_w", required=False),
            positive("beam_inertia", "Second moment of area of the sliding beam.", "cm**4", "I_1", required=False),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E", required=False),
            positive("box_modulus", "Section modulus of the box at the frame.", "cm**3", "W_2", required=False),
            positive("pad_area", "Area of the front pad.", "cm**2", "A_p", required=False),
        ),
        outputs=(
            Output("front_pad", "Load on the front pad.", "kN", "R_1"),
            Output("rear_pad", "Load on the rear pad.", "kN", "R_2"),
            Output("beam_moment", "Moment in the sliding beam at the front pad.", "kN*m", "M_1"),
            Output("beam_shear", "Largest shear force in the sliding beam.", "kN", "Q"),
            Output("beam_stress", "Bending stress in the sliding beam.", "MPa", "σ_1"),
            Output("shear_stress", "Mean shear stress in its webs.", "MPa", "τ"),
            Output("equivalent_stress", "Both stresses together.", "MPa", "σ_v"),
            Output("box_moment", "Moment in the box at the frame.", "kN*m", "M_2"),
            Output("box_stress", "Bending stress in the box there.", "MPa", "σ_2"),
            Output("pad_pressure", "Pressure on the front pad.", "MPa", "p"),
            Output("bending_movement", "Foot moves up from bending of the beam.", "mm", "f_1"),
            Output("gap_movement", "Foot moves up from the play.", "mm", "f_2"),
            Output("foot_movement", "Both together.", "mm", "f"),
        ),
        formulas=(
            "R_2 = R·c/e, R_1 = R + R_2, Q = max(R, R_2)",
            "M_1 = R·c, σ_1 = M_1/W_1, τ = Q/A_w, σ_v = √(σ_1² + 3·τ²)",
            "M_2 = R·(c + b), σ_2 = M_2/W_2, p = R_1/A_p",
            "f_1 = R·c²·(c + e)/(3·E·I_1), f_2 = s·c/e, f = f_1 + f_2",
        ),
        assumptions=(
            "The beam rests on two pads, one at the front edge of the box and one at the rear end of the beam.",
            "The own weight of the beam is left out, which is on the safe side here.",
        ),
        limitations=(
            "The largest bending and shear stress are added at one point, which is on the safe side.",
            "Side forces at the foot and bending of the box and the frame are left out.",
            "The walls near the pads bend locally. Check them as plates below a patch load.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6001", "mechanical/K-6004", "mechanical/K-4102", "mechanical/K-2010"),
        formula=_formula,
    )
)
