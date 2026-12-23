"""mechanical/K-4301 — column of a pillar jib crane."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4301"


def _formula(v, ctx):
    reach, height, load, weight = v["reach"], v["jib_height"], v["load"], v["jib_weight"]
    column = v["elastic_modulus"] * 1e6 * v["column_inertia"] * 1e-8
    jib = v["elastic_modulus"] * 1e6 * v["jib_inertia"] * 1e-8
    moment = load * reach + weight * reach**2 / 2.0
    axial = load + weight * reach + v["column_weight"]
    turn = moment * height / column
    push = moment * height**2 / (2.0 * column)
    bend = load * reach**3 / (3.0 * jib) + weight * reach**4 / (8.0 * jib)
    drop = turn * reach + bend
    only = load * reach**2 * height / column + load * reach**3 / (3.0 * jib)
    ratio = (reach + height) / only
    stress = moment * 1e3 / v["column_modulus"] + axial * 10.0 / v["column_area"]
    if ratio < v["deflection_limit"]:
        ctx.warn("too_soft", "The hook sinks more than the limit allows. A stiffer column helps most.")
    return {
        "column_moment": moment,
        "axial_force": axial,
        "column_stress": stress,
        "head_rotation": turn * 1000.0,
        "head_displacement": push * 1000.0,
        "jib_bending": bend * 1000.0,
        "hook_deflection": drop * 1000.0,
        "load_deflection": only * 1000.0,
        "deflection_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pillar jib crane: moment, stress and deflection",
        version="1.0.0",
        summary="Moment and stress in the column of a pillar jib crane, and how far the hook sinks from the bending of column and jib.",
        keywords=(
            "pillar jib crane deflection",
            "free standing jib crane column",
            "slewing jib crane post moment",
            "jib crane hook deflection",
            "立柱式悬臂起重机 挠度",
            "悬臂吊 立柱 弯矩",
            "旋臂起重机 立柱 应力",
        ),
        inputs=(
            positive("reach", "Largest distance of the hook from the axis of the column.", "m", "a"),
            positive("jib_height", "Height of the jib above the base plate.", "m", "H"),
            positive("load", "Load with its dynamic factor, plus trolley and hoist.", "kN", "P"),
            optional_zero("jib_weight", "Weight of the jib per metre.", "kN/m", "q", "not counted"),
            optional_zero("column_weight", "Weight of the column and its fittings.", "kN", "G_c", "not counted"),
            positive("column_inertia", "Second moment of area of the column.", "cm**4", "I_c"),
            positive("column_modulus", "Section modulus of the column.", "cm**3", "W_c"),
            positive("column_area", "Area of the column.", "cm**2", "A_c"),
            positive("jib_inertia", "Second moment of area of the jib for vertical bending.", "cm**4", "I_j"),
            positive("elastic_modulus", "Elastic modulus of the steel.", "GPa", "E"),
            Param(
                "deflection_limit",
                "Smallest ratio of reach plus height to deflection that you accept.",
                symbol="λ_min",
                default=0.0,
                default_reason="no limit",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("column_moment", "Moment in the column, the same from top to base.", "kN*m", "M"),
            Output("axial_force", "Vertical force at the base.", "kN", "N"),
            Output("column_stress", "Largest compressive stress in the column.", "MPa", "σ"),
            Output("head_rotation", "Rotation of the top of the column.", "mrad", "θ"),
            Output("head_displacement", "Sideways movement of the top of the column.", "mm", "u"),
            Output("jib_bending", "Part of the deflection from the jib alone.", "mm", "δ_j"),
            Output("hook_deflection", "Deflection at the hook from load and jib weight.", "mm", "δ"),
            Output("load_deflection", "Part of the deflection from the load alone.", "mm", "δ_P"),
            Output("deflection_ratio", "Reach plus height, divided by the deflection from the load.", "1", "λ"),
        ),
        formulas=(
            "M = P·a + q·a²/2, N = P + q·a + G_c",
            "σ = M/W_c + N/A_c",
            "θ = M·H/(E·I_c), u = M·H²/(2·E·I_c)",
            "δ_j = P·a³/(3·E·I_j) + q·a⁴/(8·E·I_j), δ = θ·a + δ_j",
            "δ_P = P·a²·H/(E·I_c) + P·a³/(3·E·I_j), λ = (a + H)/δ_P",
        ),
        assumptions=(
            "The base is rigid, and column and jib have the same section over their length.",
            "The bearing of the jib is rigid and the jib has no tie.",
        ),
        limitations=(
            "Soft anchor bolts and a soft foundation let the hook sink more.",
            "Buckling of the column, side bending of the jib and bending of its lower flange under the trolley are separate checks.",
            "The force that swings the jib and the wind outdoors are not included.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4305", "mechanical/K-8001"),
        formula=_formula,
    )
)
