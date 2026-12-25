"""mechanical/R-9008 — Walls of the star-shaped cell between round silos (GB 50077)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    gb50010,
)
from ._silo import SCOPE_SILO, gb50077

CALC_ID = "mechanical/R-9008"


def _formula(v, ctx):
    p, inner, thick = v["goods_factor"] * v["pressure"], v["diameter"], v["thickness"] / 1000.0
    middle = inner + thick
    angle, point = math.radians(v["half_angle"]), math.radians(v["point_angle"])
    if point > angle:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the point lies outside the arc of the cell.",
            hint="point_angle goes from 0 at the middle of the arc to half_angle at its end.",
        )
    sin, cos = math.sin(angle), math.cos(angle)
    result = {}
    if v["layout"] == "two_rows":
        lever, share = p * (inner + 2.0 * thick) * middle * sin / 4.0, sin / angle
        push = p * (inner + 2.0 * thick) / 2.0
        moments = [lever * (x - share) for x in (1.0, cos, math.cos(point))]
        forces = [push * (1.0 - sin * x) for x in (1.0, cos, math.cos(point))]
    else:
        ring = p * middle
        moments = [ring * middle * (0.3183 - 0.3535 * x) for x in (1.0, cos, math.cos(point))]
        forces = [-0.7071 * ring * x for x in (1.0, cos, math.cos(point))]
        result["joint_moment"] = 0.0683 * ring * middle
        result["joint_force"] = -0.5 * ring
        result["end_shear"] = 0.7071 * ring * sin
        result["joint_shear"] = 0.5 * ring
        moments[0] = -0.0352 * ring * middle
    worst = max(abs(x) for x in (*moments, result.get("joint_moment", 0.0)))
    depth = v["thickness"] - v["bar_edge"]
    if depth <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_edge is larger than the thickness.",
            hint="It is the distance from the face to the middle of the hoop bars.",
        )
    fc, fy = CONCRETE[v["concrete"]][0], STEEL[v["steel"]][1]
    full = worst * 1e3 / (fc * depth**2)
    if full > 0.35:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is too thin for the moment {worst:.4g} kN·m/m.",
            hint="Choose a thicker wall or a stronger concrete.",
        )
    area = 1000.0 * fc * depth * (1.0 - math.sqrt(1.0 - 2.0 * full)) / fy
    return {
        "middle_moment": moments[0],
        "end_moment": moments[1],
        "point_moment": moments[2],
        "middle_force": forces[0],
        "end_force": forces[1],
        "point_force": forces[2],
        "largest_moment": worst,
        "bending_bars": area,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Walls of the star-shaped cell between round silos (GB 50077)",
        version="1.0.0",
        summary="Moments and forces in the walls of the star-shaped cell between round concrete silos that stand in two or three rows, to GB 50077, annex G.",
        keywords=(
            "star cell",
            "interstice bin",
            "silo group",
            "grouped silos",
            "ring wall",
            "星仓",
            "群仓",
            "筒仓",
            "仓壁弯矩",
            "GB 50077",
        ),
        inputs=(
            Param(
                "layout",
                "two_rows: the star cell is full and lies between four silos. three_rows: a silo between full and empty neighbours.",
                kind="choice",
                choices=("two_rows", "three_rows"),
            ),
            positive("pressure", "Side pressure of the goods, characteristic value (R-9004).", "kPa", "p_h"),
            positive("diameter", "Inner diameter of the round silos.", "m", "d_n"),
            positive("thickness", "Thickness of the silo wall.", "mm", "t"),
            Param(
                "half_angle",
                "Half of the angle of the wall arc that belongs to the star cell, from its middle to the joint.",
                unit="deg",
                symbol="θ",
                hard_min=10.0,
                hard_max=45.0,
            ),
            Param(
                "point_angle",
                "Angle of a further point from the middle of the arc.",
                unit="deg",
                symbol="α_1",
                default=0.0,
                default_reason="the middle of the arc",
                hard_min=0.0,
                hard_max=45.0,
            ),
            CONCRETE_GRADE,
            BARS,
            Param(
                "bar_edge",
                "Distance from the face to the middle of the hoop bars.",
                unit="mm",
                symbol="a_s",
                default=40.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "goods_factor",
                "Partial factor of the stored goods.",
                unit="1",
                symbol="γ_Q",
                default=1.3,
                default_reason="GB 50077, 4.1.6",
                hard_min=1.0,
                hard_max=1.6,
            ),
        ),
        outputs=(
            Output("middle_moment", "Moment at the middle A of the arc.", "kN*m/m", "M_A"),
            Output("end_moment", "Moment at the end B of the arc.", "kN*m/m", "M_B"),
            Output("point_moment", "Moment at the chosen point C.", "kN*m/m", "M_C"),
            Output("middle_force", "Hoop force at A.", "kN/m", "F_A"),
            Output("end_force", "Hoop force at B.", "kN/m", "F_B"),
            Output("point_force", "Hoop force at C.", "kN/m", "F_C"),
            Output("joint_moment", "three_rows: moment at the joint D of two silos.", "kN*m/m", "M_D"),
            Output("joint_force", "three_rows: hoop force at D.", "kN/m", "F_D"),
            Output("end_shear", "three_rows: shear force at B.", "kN/m", "V_B"),
            Output("joint_shear", "three_rows: shear force at D.", "kN/m", "V_D"),
            Output("largest_moment", "Largest of these moments, without its sign.", "kN*m/m", "M_max"),
            Output("bending_bars", "Hoop bars at each face for this moment alone.", "mm**2/m", "A_s"),
        ),
        formulas=(
            "two_rows: M_A = p·(d_n + 2·t)·(d_n + t)·sin(θ)·(1 − sin(θ)/θ)/4, M_B and M_C with cos(θ) and cos(α_1) in place of 1",
            "two_rows: F_A = p·(d_n + 2·t)·(1 − sin(θ))/2, F_B = p·(d_n + 2·t)·(1 − sin(θ)·cos(θ))/2",
            "three_rows: M_A = −0.0352·p·(d_n + t)², M_D = 0.0683·p·(d_n + t)²",
            "three_rows: M_B = (0.3183 − 0.3535·cos(θ))·p·(d_n + t)²",
            "three_rows: F_A = −0.7071·p·(d_n + t), F_B = F_A·cos(θ), F_D = −0.5·p·(d_n + t)",
            "three_rows: V_B = 0.7071·p·(d_n + t)·sin(θ), V_D = 0.5·p·(d_n + t)",
            "p = γ_Q·p_h, A_s = f_c·h_0·(1 − √(1 − 2·M_max/(f_c·h_0²)))/f_y with h_0 = t − a_s, per metre",
        ),
        assumptions=(
            "Each arc is a strip one metre high of a ring with a constant thickness.",
            "The signs are those of the figures G.0.1 and G.0.2 of the code.",
        ),
        limitations=(
            SCOPE_SILO,
            "In the copy that was read, the equations for three rows have d_n + t only once in the moments and not at all in the forces, so their units do not fit. Here the missing width is added. A ring under two opposite pairs of forces gives the same factors: 1/π, √2/4 and 0.0683.",
            "The code compares several methods for star cells, and their results differ by a factor of six. Use a frame or shell model for large groups.",
            "The bars are for the moment alone. Add those for the hoop force, and check the wall of the round silo when it is full (R-9001).",
        ),
        sources=(
            gb50077("Annex G", "Forces in the walls of star-shaped cells."),
            gb50010("6.2.10", "Bars for the moment."),
        ),
        related=(
            "mechanical/R-9001",
            "mechanical/R-9004",
            "mechanical/R-9005",
        ),
        formula=_formula,
    )
)
