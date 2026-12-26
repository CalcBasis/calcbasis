"""mechanical/J-6504 — mechanically jointed timber column (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import E_05, EC5_SCOPE, F_CD, TIMBER, column_factor, en1995

CALC_ID = "mechanical/J-6504"


def _formula(v, ctx):
    outer, length = v["flange_width"] * v["flange_depth"], 1000.0 * v["buckling_length"]
    area = 2.0 * outer + v["web_width"] * v["web_depth"]
    joint = 1.0 / (1.0 + math.pi**2 * v["modulus"] * outer * v["spacing"] / (v["slip_modulus"] * length**2))
    arm = (v["flange_depth"] + v["web_depth"]) / 2.0
    inertia = 2.0 * outer * (v["flange_depth"] ** 2 / 12.0 + joint * arm**2)
    inertia += v["web_width"] * v["web_depth"] ** 3 / 12.0
    slender = length * math.sqrt(area / inertia)
    relative = slender / math.pi * math.sqrt(v["compressive_strength_k"] / v["modulus_5"])
    factor = column_factor(relative, v["timber"])
    capacity = factor * v["compressive_strength"] * area / 1000.0
    shear = v["axial_force"] * min(max(slender, 30.0), 60.0) / (3600.0 * factor)
    if v["axial_force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The column buckles under this force.")
    return {
        "joint_factor": joint,
        "effective_inertia": inertia,
        "slenderness": slender,
        "relative_slenderness": relative,
        "buckling_factor": factor,
        "capacity": capacity,
        "utilization": v["axial_force"] / capacity,
        "shear_force": shear,
        "fastener_force": 1000.0 * joint * outer * arm * v["spacing"] * shear / inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mechanically jointed timber column (Eurocode 5)",
        version="1.0.0",
        summary="Buckling strength of an I or box column whose timber parts are nailed, screwed or bolted together, and the force on one fastener.",
        keywords=(
            "built-up column",
            "mechanically jointed column",
            "effective slenderness",
            "slip",
            "nailed column",
            "组合柱",
            "机械连接",
            "换算长细比",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            TIMBER,
            Param(
                "flange_width",
                "Width of each outer part.",
                unit="mm",
                symbol="b_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_depth",
                "Thickness of each outer part, in the buckling direction.",
                unit="mm",
                symbol="h_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_width",
                "Width of the middle part, for a box the sum of both webs.",
                unit="mm",
                symbol="b_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_depth",
                "Depth of the middle part, in the buckling direction.",
                unit="mm",
                symbol="h_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("buckling_length", "Buckling length.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "modulus",
                "Mean modulus of elasticity of all parts.",
                unit="MPa",
                symbol="E_mean",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            E_05,
            F_CD,
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength along the grain.",
                unit="MPa",
                symbol="f_c,0,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing",
                "Spacing of the fasteners in each joint, all rows put in one.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip_modulus",
                "Slip modulus K_u of one fastener, from mechanical/J-7213.",
                unit="N/mm",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Design compression.",
                unit="kN",
                symbol="F_c,d",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("joint_factor", "Share of the full composite action.", "1", "γ"),
            Output("effective_inertia", "Effective second moment of area.", "mm**4", "I_ef"),
            Output("slenderness", "Effective slenderness.", "1", "λ_ef"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_rel"),
            Output("buckling_factor", "Buckling factor.", "1", "k_c"),
            Output("capacity", "Design capacity for buckling across the joints.", "kN", "N_R"),
            Output("utilization", "Utilization, 0 without a force.", "1", "U"),
            Output("shear_force", "Shear force that the joints must carry.", "kN", "V_d"),
            Output("fastener_force", "Force on one fastener.", "N", "F_1"),
        ),
        formulas=(
            "λ_ef = l·√(A_tot/I_ef)",
            "I_ef = 2·(b_1·h_1³/12 + γ·b_1·h_1·a²) + b_2·h_2³/12, a = (h_1 + h_2)/2",
            "γ = 1/(1 + π²·E_mean·b_1·h_1·s/(K·l²))",
            "N_R = k_c·f_c,0,d·A_tot",
            "V_d = F_c,d/(120·k_c) (λ_ef < 30), F_c,d·λ_ef/(3600·k_c), F_c,d/(60·k_c) (λ_ef ≥ 60)",
            "F_1 = γ·b_1·h_1·a·s·V_d/I_ef",
        ),
        assumptions=(
            "Hinged ends, parts over the full length, and an axial force in the centre of the section.",
            "The two outer parts are alike and all parts have the same modulus.",
        ),
        limitations=(
            EC5_SCOPE,
            "Buckling in the other direction is not covered: add the capacities of the single parts, each with its own slenderness (C.1.2(1)), from mechanical/J-6406.",
            "Spaced columns with packs or gussets and lattice columns follow other rules of Annex C.",
            "The end faces must press on all parts evenly.",
        ),
        sources=(en1995("Annex C.1, C.2 and Annex B", "Equations C.1 to C.5, B.1, B.5 and B.10."),),
        related=(
            "mechanical/J-6503",
            "mechanical/J-6406",
            "mechanical/J-6707",
            "mechanical/J-7213",
        ),
        formula=_formula,
    )
)
