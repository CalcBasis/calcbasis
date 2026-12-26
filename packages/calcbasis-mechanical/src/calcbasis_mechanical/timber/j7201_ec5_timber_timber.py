"""mechanical/J-7201 — timber to timber joint with dowel-type fasteners (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    AXIAL_K,
    EC5_SCOPE,
    EFFECTIVE_NUMBER,
    FASTENER,
    FASTENER_D,
    GAMMA_JOINT,
    K_MOD,
    YIELD_MOMENT,
    en1995,
    yield_part,
    yield_plus_rope,
)

CALC_ID = "mechanical/J-7201"


def _formula(v, ctx):
    first, second, diameter = v["embedment_1"], v["embedment_2"], v["diameter"]
    thick_1, thick_2, moment = v["thickness_1"], v["thickness_2"], v["yield_moment"]
    ratio, depth = second / first, thick_2 / thick_1
    crush_1, crush_2 = first * thick_1 * diameter, second * thick_2 * diameter
    turn_1 = yield_part(first, thick_1, diameter, moment, ratio)
    hinges = 1.15 * math.sqrt(2.0 * ratio / (1.0 + ratio)) * math.sqrt(2.0 * moment * first * diameter)
    if v["shear"] == "single":
        root = math.sqrt(ratio + 2.0 * ratio**2 * (1.0 + depth + depth**2) + ratio**3 * depth**2)
        tilt = crush_1 / (1.0 + ratio) * (root - ratio * (1.0 + depth))
        turn_2 = yield_part(second, thick_2, diameter, moment, 1.0 / ratio)
        modes = [(1, crush_1, False), (2, crush_2, False), (3, tilt, True), (4, turn_1, True), (5, turn_2, True)]
        modes.append((6, hinges, True))
    else:
        modes = [(7, crush_1, False), (8, 0.5 * crush_2, False), (9, turn_1, True), (10, hinges, True)]
    mode, total, rope = yield_plus_rope(modes, v["fastener"], 1000.0 * v["axial_capacity"])
    planes = 1 if v["shear"] == "single" else 2
    design = v["modification_factor"] * total / v["material_factor"] * planes * v["effective_number"] / 1000.0
    if v["force"] > design * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint is not strong enough.")
    return {
        "characteristic_capacity": total / 1000.0,
        "design_capacity": design,
        "utilization": v["force"] / design,
        "mode": mode,
        "rope_part": rope / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber to timber joint with dowel-type fasteners (Eurocode 5)",
        version="1.0.0",
        summary="Shear capacity of a nail, screw, bolt or dowel between timber or board members from the Johansen yield modes with the rope effect.",
        keywords=(
            "Johansen",
            "yield mode",
            "single shear",
            "double shear",
            "rope effect",
            "nail",
            "bolt",
            "dowel",
            "屈服模式",
            "绳索效应",
            "抗侧承载力",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "shear",
                "single: two members. double: three members with equal outer ones.",
                kind="choice",
                choices=("single", "double"),
            ),
            FASTENER,
            FASTENER_D,
            Param(
                "thickness_1",
                "Thickness of the member at the head, or of one outer member of three. In double shear the smaller of that and the penetration at the point.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness_2",
                "Penetration in the member at the point, or thickness of the middle member.",
                unit="mm",
                symbol="t_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "embedment_1",
                "Characteristic embedment strength of member 1, from mechanical/J-7203 or J-7206.",
                unit="MPa",
                symbol="f_h,1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "embedment_2",
                "Characteristic embedment strength of member 2.",
                unit="MPa",
                symbol="f_h,2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            YIELD_MOMENT,
            AXIAL_K,
            K_MOD,
            GAMMA_JOINT,
            EFFECTIVE_NUMBER,
            Param(
                "force",
                "Design force on the joint. Brings the utilization.",
                unit="kN",
                symbol="F_J",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "characteristic_capacity", "Characteristic capacity of one fastener per shear plane.", "kN", "F_v,k"
            ),
            Output("design_capacity", "Design capacity of the joint, all planes and fasteners.", "kN", "F_v,d"),
            Output("utilization", "Utilization of the joint, 0 without a force.", "1", "U"),
            Output(
                "mode",
                "Mode that governs: 1 to 6 for (a) to (f) in single shear, 7 to 10 for (g), (h), (j), (k) in double shear.",
                "1",
                "m",
            ),
            Output("rope_part", "Part of the capacity from the rope effect.", "kN", "F_t"),
        ),
        formulas=(
            "β = f_h,2/f_h,1",
            "single: (a) f_h,1·t_1·d, (b) f_h,2·t_2·d",
            "(c) f_h,1·t_1·d/(1 + β)·(√(β + 2·β²·(1 + t_2/t_1 + (t_2/t_1)²) + β³·(t_2/t_1)²) - β·(1 + t_2/t_1)) + F_ax/4",
            "(d), (j) 1.05·f_h,1·t_1·d/(2 + β)·(√(2·β·(1 + β) + 4·β·(2 + β)·M_y/(f_h,1·d·t_1²)) - β) + F_ax/4",
            "(e) 1.05·f_h,1·t_2·d/(1 + 2·β)·(√(2·β²·(1 + β) + 4·β·(1 + 2·β)·M_y/(f_h,1·d·t_2²)) - β) + F_ax/4",
            "(f), (k) 1.15·√(2·β/(1 + β))·√(2·M_y·f_h,1·d) + F_ax/4",
            "double: (g) f_h,1·t_1·d, (h) 0.5·f_h,2·t_2·d",
        ),
        assumptions=(
            "The rope effect is a quarter of the withdrawal capacity, up to a share of the yield part: 15 % for smooth round nails, 25 % for square nails and bolts, 50 % for other nails, 100 % for screws and none for dowels.",
        ),
        limitations=(
            EC5_SCOPE,
            "The characteristic value follows the standard; the design value is k_mod times it over γ_M.",
            "Nails need a penetration of at least 8 diameters, or 6 if they are not smooth.",
            "Check splitting (mechanical/J-7210), spacing (J-7212) and the members on their own.",
            "With more than two shear planes the modes of the planes must fit each other (8.1.3).",
        ),
        sources=(en1995("8.2.2", "Equations 8.6 to 8.8 and the limits of the rope effect."),),
        related=(
            "mechanical/J-7202",
            "mechanical/J-7203",
            "mechanical/J-7206",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
