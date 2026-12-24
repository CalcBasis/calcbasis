"""mechanical/K-3312 — bolted joint between a main girder and an end carriage."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-3312"


def _formula(v, ctx):
    rows, columns, long, wide = v["rows"], v["columns"], v["row_pitch"], v["column_pitch"]
    count = rows * columns
    if count < 2:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the joint needs two bolts or more.", hint="Raise rows or columns."
        )
    polar = columns * long**2 * rows * (rows**2 - 1.0) / 12.0 + rows * wide**2 * columns * (columns**2 - 1.0) / 12.0
    share = 1.0 / v["planes"]
    moment = v["joint_moment"] * 1000.0  # kN·mm
    far_y, far_x = (rows - 1.0) * long / 2.0, (columns - 1.0) * wide / 2.0
    along = share * (v["force_along"] / count + moment * far_x / polar)
    across = share * (v["force_across"] / count + moment * far_y / polar)
    worst = math.hypot(along, across)
    out = {
        "bolt_force": worst,
        "moment_part": share * moment * math.hypot(far_x, far_y) / polar,
        "direct_part": share * math.hypot(v["force_along"], v["force_across"]) / count,
        "bolt_count": count * v["planes"],
        "polar_sum": polar / 100.0,
    }
    if v["bolt_capacity"] is not None:
        out["utilization"] = 100.0 * worst / v["bolt_capacity"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", "The corner bolt gets more than its permissible force.")
    if v["bolt_diameter"] is not None:
        out["shear_stress"] = 1000.0 * worst / (math.pi * v["bolt_diameter"] ** 2 / 4.0)
        if v["plate_thickness"] is not None:
            out["bearing_stress"] = 1000.0 * worst / (v["bolt_diameter"] * v["plate_thickness"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolted joint between main girder and end carriage",
        version="1.0.0",
        summary="Force in the corner bolt of the flat joint between a bridge girder and its end carriage, from the horizontal frame moment and the forces of skewing and braking.",
        keywords=(
            "crane girder to end carriage bolted joint",
            "end truck connection bolts bridge crane",
            "bolt group horizontal frame moment crane",
            "主梁 端梁 连接 螺栓",
            "端梁 主梁 法兰 搭接 螺栓 受力",
            "桥式起重机 主端梁 连接 计算",
        ),
        inputs=(
            optional_zero(
                "joint_moment", "Moment in the horizontal plane at the joint, by amount.", "kN*m", "M_h", "no moment"
            ),
            optional_zero("force_along", "Horizontal force along the girder, by amount.", "kN", "H_1", "none given"),
            optional_zero("force_across", "Horizontal force along the rail, by amount.", "kN", "H_2", "none given"),
            Param("rows", "Bolts in a line along the girder.", symbol="n_1", whole=True, hard_min=1.0, hard_max=40.0),
            Param(
                "columns", "Lines of bolts beside each other.", symbol="n_2", whole=True, hard_min=1.0, hard_max=40.0
            ),
            positive("row_pitch", "Bolt distance along the girder.", "mm", "p_1"),
            positive("column_pitch", "Distance of the lines.", "mm", "p_2"),
            Param(
                "planes",
                "Equal plates that share the load, for example top and bottom flange.",
                symbol="k",
                whole=True,
                default=1.0,
                default_reason="one plate",
                hard_min=1.0,
                hard_max=4.0,
            ),
            positive(
                "bolt_capacity",
                "Permissible force of one bolt in this joint, by friction or by shear.",
                "kN",
                "F_a",
                required=False,
            ),
            positive("bolt_diameter", "Shank diameter, for bolts in shear.", "mm", "d", required=False),
            positive("plate_thickness", "Thinner plate, for the pressure on the hole.", "mm", "t", required=False),
        ),
        outputs=(
            Output("bolt_force", "Force of the corner bolt.", "kN", "F_b"),
            Output("moment_part", "Part of it from the moment.", "kN", "F_M"),
            Output("direct_part", "Part of it from the forces.", "kN", "F_H"),
            Output("utilization", "Bolt force in percent of the permissible one.", "percent", "η"),
            Output("shear_stress", "Shear stress in the shank.", "MPa", "τ"),
            Output("bearing_stress", "Pressure on the hole.", "MPa", "σ_l"),
            Output("bolt_count", "Number of bolts in all plates.", "1", "n"),
            Output("polar_sum", "Sum of the squared bolt distances from the middle of one plate.", "cm**2", "I_p"),
        ),
        formulas=(
            "I_p = n_2·p_1²·n_1·(n_1² − 1)/12 + n_1·p_2²·n_2·(n_2² − 1)/12",
            "y = (n_1 − 1)·p_1/2, x = (n_2 − 1)·p_2/2",
            "F_1 = [H_1/(n_1·n_2) + M_h·x/I_p]/k, F_2 = [H_2/(n_1·n_2) + M_h·y/I_p]/k",
            "F_b = √(F_1² + F_2²), F_M = M_h·√(x² + y²)/(I_p·k), F_H = √(H_1² + H_2²)/(n_1·n_2·k)",
            "η = F_b/F_a, τ = 4·F_b/(π·d²), σ_l = F_b/(d·t), n = k·n_1·n_2",
        ),
        assumptions=(
            "The plates are stiff in their plane, so the bolt forces grow evenly from the middle of the group.",
            "The signs are such that forces and moment add up at one corner.",
            "The girder rests on the end carriage or on a bracket, so the bolts carry no vertical force.",
        ),
        limitations=(
            INDIAN,
            "If the girder hangs on the bolts, the vertical load adds pull or shear. Use the page for bolted flanges.",
            "Get the horizontal moment from the page for the bridge frame under skewing forces.",
            "Do not count on friction bolts and fitted bolts together.",
            "The plates need their own check at the net section.",
        ),
        sources=(
            STATICS,
            is807("clause 23", "Gusset plate with bolts in reamed holes. The bolt force is derived from statics."),
        ),
        related=(
            "mechanical/K-3006",
            "mechanical/K-2105",
            "mechanical/K-3409",
            "mechanical/K-3302",
        ),
        formula=_formula,
    )
)
