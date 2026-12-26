"""mechanical/J-7202 — steel to timber joint with dowel-type fasteners (Eurocode 5)."""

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
    between,
    en1995,
    yield_plus_rope,
)

CALC_ID = "mechanical/J-7202"


def _formula(v, ctx):
    diameter, thick, strength, moment = v["diameter"], v["timber_thickness"], v["embedment"], v["yield_moment"]
    crush = strength * thick * diameter
    turn = crush * (math.sqrt(2.0 + 4.0 * moment / (strength * diameter * thick**2)) - 1.0)
    one_hinge = 1.15 * math.sqrt(2.0 * moment * strength * diameter)
    two_hinges = 2.3 * math.sqrt(moment * strength * diameter)
    axial = 1000.0 * v["axial_capacity"]
    if v["layout"] == "inner":
        stiff = soft = [(6, crush, False), (7, turn, True), (8, two_hinges, True)]
    elif v["layout"] == "single":
        soft = [(1, 0.4 * crush, False), (2, one_hinge, True)]
        stiff = [(3, crush, False), (4, turn, True), (5, two_hinges, True)]
    else:
        soft = [(9, 0.5 * crush, False), (10, one_hinge, True)]
        stiff = [(9, 0.5 * crush, False), (11, two_hinges, True)]
    share = min(max(2.0 * v["plate_thickness"] / diameter - 1.0, 0.0), 1.0)  # 0 thin, 1 thick
    thin, solid = (yield_plus_rope(modes, v["fastener"], axial) for modes in (soft, stiff))
    mode = solid[0] if share > 0.0 else thin[0]
    total, rope = (between(thin[i], solid[i], share) for i in (1, 2))
    planes = 1 if v["layout"] == "single" else 2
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
        name="Steel to timber joint with dowel-type fasteners (Eurocode 5)",
        version="1.0.0",
        summary="Shear capacity of a nail, screw, bolt or dowel between a steel plate and timber, for thin, thick and slotted-in plates.",
        keywords=(
            "steel to timber",
            "steel plate",
            "slotted-in plate",
            "thin plate",
            "thick plate",
            "Johansen",
            "rope effect",
            "钢-木连接",
            "钢板",
            "内插钢板",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "layout",
                "single: one plate on one side. inner: one plate in the middle of the timber, two planes. outer: plates on both sides, two planes.",
                kind="choice",
                choices=("single", "inner", "outer"),
            ),
            FASTENER,
            FASTENER_D,
            Param(
                "plate_thickness",
                "Thickness of a steel plate.",
                unit="mm",
                symbol="t_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "timber_thickness",
                "single: penetration in the timber. inner: thickness of one timber part, or the penetration if smaller. outer: full thickness of the timber.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "embedment",
                "Characteristic embedment strength of the timber, from mechanical/J-7203 or J-7206.",
                unit="MPa",
                symbol="f_h",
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
                "Mode that governs, 1 to 11 for (a), (b), (c), (d), (e), (f), (g), (h), (j) or (l), (k), (m). Between a thin and a thick plate it is the mode of the thick one.",
                "1",
                "m",
            ),
            Output("rope_part", "Part of the capacity from the rope effect.", "kN", "F_t"),
        ),
        formulas=(
            "thin plate (t_p ≤ 0.5·d): (a) 0.4·f_h·t_1·d, (b) 1.15·√(2·M_y·f_h·d) + F_ax/4",
            "thick plate (t_p ≥ d) or inner plate: (c), (f) f_h·t_1·d",
            "(d), (g) f_h·t_1·d·(√(2 + 4·M_y/(f_h·d·t_1²)) - 1) + F_ax/4",
            "(e), (h) 2.3·√(M_y·f_h·d) + F_ax/4",
            "outer plates: (j), (l) 0.5·f_h·t_1·d, (k) thin 1.15·√(2·M_y·f_h·d) + F_ax/4, (m) thick 2.3·√(M_y·f_h·d) + F_ax/4",
            "0.5·d < t_p < d: straight line between thin and thick",
        ),
        assumptions=(
            "A plate counts as thick only if its holes are less than 0.1 diameters too wide.",
            "The rope effect has the same limits as in mechanical/J-7201.",
        ),
        limitations=(
            EC5_SCOPE,
            "The characteristic value follows the standard; the design value is k_mod times it over γ_M.",
            "Check the steel plate on its own to EN 1993.",
            "Near a loaded end the timber around the group can tear out: use mechanical/J-7211.",
        ),
        sources=(en1995("8.2.3, 8.2.2", "Equations 8.9 to 8.13 and the limits of the rope effect."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7206",
            "mechanical/J-7211",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
