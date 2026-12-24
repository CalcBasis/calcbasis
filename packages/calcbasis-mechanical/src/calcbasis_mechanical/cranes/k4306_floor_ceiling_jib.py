"""mechanical/K-4306 — jib crane with a column between floor and ceiling."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4306"


def _formula(v, ctx):
    height, low = v["bearing_distance"], v["jib_height"]
    high = height - low
    if high < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the jib is above the upper bearing.",
            hint="Measure the height of the jib from the lower bearing.",
        )
    load, own = v["load_factor"] * v["load_mass"] * GRAVITY, v["jib_mass"] * GRAVITY
    moment = load * v["reach"] + own * v["jib_center"]
    side = moment / height
    down = load + own + v["column_mass"] * GRAVITY
    result = {
        "jib_moment": moment,
        "side_force": side,
        "foot_load": down,
        "moment_below": side * low,
        "moment_above": side * high,
    }
    if v["column_modulus"] is not None:
        largest = side * max(low, high) * 1000.0 / v["column_modulus"]
        if v["column_area"] is not None:
            largest += down * 10.0 / v["column_area"]
        result["column_stress"] = largest
    if v["column_inertia"] is not None and v["elastic_modulus"] is not None:
        stiff = v["elastic_modulus"] * v["column_inertia"] * 0.01  # kN·m²
        turn = moment * (low**3 + high**3) / (3.0 * stiff * height**2)
        result["column_rotation"] = turn * 1000.0
        result["hook_drop"] = turn * v["reach"] * 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Jib crane between floor and ceiling",
        version="1.0.0",
        summary="Side forces at the floor and ceiling bearings of a jib crane with a turning column, the moments and stress in the column, and how far the hook sinks from its bending.",
        keywords=(
            "mast type jib crane top bearing",
            "floor to ceiling jib crane force on roof",
            "jib crane with two bearings column moment",
            "天地支承 悬臂起重机",
            "上下支承 立柱 悬臂吊 水平力",
            "旋转立柱 起重机 顶部反力",
        ),
        inputs=(
            positive("load_mass", "Mass of load, hoist and trolley.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("reach", "Distance of the hook from the column axis.", "m", "R"),
            optional_zero("jib_mass", "Mass of the jib.", "t", "m_a", "left out"),
            optional_zero("jib_center", "Its center from the column axis.", "m", "x_a", "at the column"),
            optional_zero("column_mass", "Mass of the column.", "t", "m_c", "left out"),
            positive("bearing_distance", "Height between lower and upper bearing.", "m", "h"),
            positive("jib_height", "Height of the jib above the lower bearing.", "m", "a"),
            positive("column_modulus", "Section modulus of the column.", "cm**3", "W", required=False),
            positive("column_area", "Area of the column.", "cm**2", "A", required=False),
            positive("column_inertia", "Second moment of area of the column.", "cm**4", "I", required=False),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E", required=False),
        ),
        outputs=(
            Output("jib_moment", "Moment of the jib on the column.", "kN*m", "M"),
            Output("side_force", "Side force at each bearing, in opposite directions.", "kN", "H"),
            Output("foot_load", "Load on the lower bearing.", "kN", "V"),
            Output("moment_below", "Column moment just below the jib.", "kN*m", "M_u"),
            Output("moment_above", "Column moment just above the jib.", "kN*m", "M_o"),
            Output("column_stress", "Largest stress in the column.", "MPa", "σ"),
            Output("column_rotation", "Rotation of the column at the jib.", "mrad", "θ"),
            Output("hook_drop", "Drop of the hook from this rotation.", "mm", "δ"),
        ),
        formulas=(
            "M = g·(φ·m_Q·R + m_a·x_a), H = M/h",
            "V = g·(φ·m_Q + m_a + m_c)",
            "M_u = H·a, M_o = H·(h − a)",
            "σ = max(M_u, M_o)/W + V/A",
            "θ = M·[a³ + (h − a)³]/(3·E·I·h²), δ = θ·R",
        ),
        assumptions=(
            "Both bearings let the column tilt a little, and the lower one alone carries the weight.",
            "The jib passes its moment into the column at one height.",
        ),
        limitations=(
            "The side force turns round with the jib. The roof or wall must take it in every direction.",
            "The upper bearing needs play upward, so that a sinking roof does not press on the column.",
            "Bending of the jib and of the roof beam makes the hook sink more.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4301", "mechanical/K-4305", "mechanical/K-4302", "mechanical/K-4310"),
        formula=_formula,
    )
)
