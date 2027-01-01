"""mechanical/J-7211 — block shear and plug shear in timber (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, GAMMA_JOINT, K_MOD, en1995, missing

CALC_ID = "mechanical/J-7211"


def _formula(v, ctx):
    thick, mode = v["timber_thickness"], v["mode"]
    if mode in "bdegh":
        if v["diameter"] is None or v["embedment"] is None or v["yield_moment"] is None:
            raise missing(
                CALC_ID, "this mode needs diameter, embedment and yield_moment.", "Give the data of the fastener."
            )
        square = v["yield_moment"] / (v["embedment"] * v["diameter"])
        if mode in "dg":
            deep = thick * (math.sqrt(2.0 + square / thick**2) - 1.0)
        else:
            deep = (1.4 if mode == "b" else 2.0) * math.sqrt(square)
    else:
        deep = 0.4 * thick if mode == "a" else thick
    if mode in "abdegh":
        area = v["net_length"] / 2.0 * (v["net_width"] + 2.0 * deep)
    else:
        area = v["net_length"] * thick
    tension = 1.5 * v["net_width"] * thick * v["tensile_strength"] / 1000.0
    shear = 0.7 * area * v["shear_strength"] / 1000.0
    design = v["modification_factor"] * max(tension, shear) / v["material_factor"]
    if v["force"] > design * (1.0 + 1e-9):
        ctx.warn("overloaded", "The timber can tear out around the group.")
    return {
        "characteristic_capacity": max(tension, shear),
        "design_capacity": design,
        "utilization": v["force"] / design,
        "tension_part": tension,
        "shear_part": shear,
        "effective_depth": deep,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Block shear and plug shear in timber (Eurocode 5)",
        version="1.0.0",
        summary="Capacity against tear-out of the timber around a group of fasteners in a steel to timber joint near a loaded end.",
        keywords=(
            "block shear",
            "plug shear",
            "tear-out",
            "fastener group",
            "块状剪切",
            "塞状剪切",
            "撕裂",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "net_width",
                "Sum of the clear distances between the holes across the grain, over the width of the group.",
                unit="mm",
                symbol="L_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "net_length",
                "Sum of the clear distances between the holes along the grain and to the end, for both edges of the group.",
                unit="mm",
                symbol="L_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "timber_thickness",
                "Thickness of the timber member, or penetration of the fastener.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mode",
                "Mode that governs the fastener, from mechanical/J-7202: a and b thin plate, c to e thick plate, f to h inner plate, j to m outer plates.",
                kind="choice",
                choices=("a", "b", "c", "d", "e", "f", "g", "h", "j", "k", "l", "m"),
            ),
            Param(
                "diameter",
                "Diameter of the fastener. Needed for the modes b, d, e, g and h.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "embedment",
                "Characteristic embedment strength. Needed for the same modes.",
                unit="MPa",
                symbol="f_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_moment",
                "Characteristic yield moment. Needed for the same modes.",
                unit="N*mm",
                symbol="M_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength",
                "Characteristic tensile strength of the timber along the grain.",
                unit="MPa",
                symbol="f_t0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Characteristic shear strength of the timber.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            K_MOD,
            GAMMA_JOINT,
            Param(
                "force",
                "Design force along the grain in this timber member. Brings the utilization.",
                unit="kN",
                symbol="F_J",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("characteristic_capacity", "Characteristic capacity.", "kN", "F_bs,k"),
            Output("design_capacity", "Design capacity.", "kN", "F_bs,d"),
            Output("utilization", "Utilization of the joint, 0 without a force.", "1", "U"),
            Output("tension_part", "Characteristic capacity of the area in tension.", "kN", "F_1"),
            Output("shear_part", "Characteristic capacity of the areas in shear.", "kN", "F_2"),
            Output("effective_depth", "Depth of the plug that tears out, or the full thickness.", "mm", "t_ef"),
        ),
        formulas=(
            "F_bs,k = max(1.5·L_t·t_1·f_t0, 0.7·A_v·f_v)",
            "modes c, f, j to m: A_v = L_v·t_1",
            "other modes: A_v = L_v/2·(L_t + 2·t_ef)",
            "t_ef: (a) 0.4·t_1, (b) 1.4·√(M_y/(f_h·d)), (e), (h) 2·√(M_y/(f_h·d)), (d), (g) t_1·(√(2 + M_y/(f_h·d·t_1²)) - 1)",
        ),
        assumptions=(
            "Tension and shear do not act together: the larger of the two parts counts.",
            "The strengths are those of the timber member at the joint.",
        ),
        limitations=(
            EC5_SCOPE,
            "Annex A is informative; National Annexes can ask for another method.",
            "The first areas follow the drawing in Figure A.1: with n fasteners in a row the length along one edge is n clear distances.",
        ),
        sources=(en1995("Annex A", "Equations A.1 to A.7."),),
        related=(
            "mechanical/J-7202",
            "mechanical/J-7207",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
