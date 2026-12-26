"""mechanical/J-8207 — drift and tie-down force of a wood shear wall (SDPWS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SDPWS_SCOPE, scope_error, sdpws2027

CALC_ID = "mechanical/J-8207"


def _formula(v, ctx):
    height, length = v["height"], v["length"]
    arm = v["arm"] or length
    if arm > length * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "arm is larger than length.", "The forces act inside the wall.")
    if v["opening_factor"] < 1.0 and v["dead_load"] > 0.0:
        raise scope_error(
            CALC_ID, "the dead load of a perforated wall is not covered.", "Leave dead_load at 0 for a perforated wall."
        )
    unit = v["force"] / (v["opening_factor"] * length)
    slipping = unit / v["unblocked_factor"]
    more = math.sqrt(max(1.0, height / length)) if v["fiberboard"] == "yes" else 1.0
    # 8 = 2/3 times 12 from ft and in; kN/m = N/mm, h**3/b in m2 = 1e6 mm2, E in GPa = 1e3 MPa
    bending = more * 2.0 / 3.0 * slipping * height**3 / length * 1e3 / (v["modulus"] * v["post_area"])
    sliding = more * slipping * height / v["stiffness"]
    lifting = more * height * v["anchor_slip"] / length
    total = bending + sliding + lifting
    pull = v["force"] * height / (v["opening_factor"] * arm)
    return {
        "deflection": total,
        "drift_ratio": total / (1000.0 * height),
        "bending_part": bending,
        "shear_part": sliding,
        "anchor_part": lifting,
        "wall_stiffness": v["force"] / total,
        "unit_shear": unit,
        "end_force": pull,
        "anchor_force": max(0.0, pull - v["dead_load"] * length**2 / (2.0 * arm)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drift and tie-down force of a wood shear wall (SDPWS)",
        version="1.0.0",
        summary="Deflection of a wood-frame shear wall from its end posts, nail slip and anchors, with its stiffness and the tension and compression at its ends, also for unblocked, fiberboard and perforated walls.",
        keywords=(
            "shear wall deflection",
            "drift",
            "hold-down",
            "tie-down",
            "overturning",
            "stiffness",
            "anchor slip",
            "end post",
            "剪力墙位移",
            "层间位移",
            "抗拔锚固",
            "倾覆",
            "刚度",
            "端柱",
            "SDPWS",
            "SDPWS 2027",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param("force", "Shear force on the wall.", unit="kN", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param("height", "Height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the wall. Perforated wall: the sum Σb_i of J-8206.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "arm",
                "Distance between the centers of the tension and the compression at the ends. Without it the length.",
                unit="m",
                symbol="b_eff",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity of the end posts.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "post_area", "Area of one end post.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "stiffness",
                "Apparent shear stiffness from the tables, with slip of the nails.",
                unit="kN/mm",
                symbol="G_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "anchor_slip",
                "Vertical movement at the ends under this force: slip and stretch of the anchor, shrinkage, crushing of the plate.",
                unit="mm",
                symbol="Δ_a",
                hard_min=0.0,
            ),
            Param(
                "unblocked_factor",
                "Factor of unblocked panels, C_ub of J-8204.",
                symbol="C_ub",
                required=False,
                default=1.0,
                default_reason="blocked panels",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "opening_factor",
                "Factor of a perforated wall, C_o of J-8206.",
                symbol="C_o",
                required=False,
                default=1.0,
                default_reason="no openings",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "fiberboard",
                "yes: structural fiberboard, which moves more when h/b is above 1.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="wood structural panels",
            ),
            Param(
                "dead_load",
                "Even dead load on the wall that holds it down, with the load factor of the combination.",
                unit="kN/m",
                symbol="w_D",
                required=False,
                default=0.0,
                default_reason="no help from dead load",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection of the top of the wall.", "mm", "δ"),
            Output("drift_ratio", "Deflection over the height.", "1", "δ/h"),
            Output("bending_part", "Deflection from the end posts.", "mm", "δ_b"),
            Output("shear_part", "Deflection from shear and nail slip.", "mm", "δ_s"),
            Output("anchor_part", "Deflection from the anchors.", "mm", "δ_a"),
            Output("wall_stiffness", "Force over deflection.", "kN/mm", "k"),
            Output("unit_shear", "Unit shear from the force.", "kN/m", "ν"),
            Output("end_force", "Tension and compression at the ends before dead load.", "kN", "T"),
            Output(
                "anchor_force", "Tension that is left for the anchor with the dead load. 0 without uplift.", "kN", "T_a"
            ),
        ),
        formulas=(
            "δ = 8·ν·h³/(E·A·b) + ν·h/(1000·G_a) + h·Δ_a/b (lb/ft, ft, psi, in², kips/in, in)",
            "ν = V/(C_o·b), divided by C_ub in the deflection of unblocked panels",
            "fiberboard with h/b > 1: δ times √(h/b)",
            "T = V·h/(C_o·b_eff), T_a = T - w_D·b²/(2·b_eff) ≥ 0",
        ),
        assumptions=(
            "The wall stands on a stiff base, for example a foundation. Movement of a floor below adds to the drift.",
            "The anchor slip belongs to this force: find the force first, then the slip from the data of the anchor.",
        ),
        limitations=(
            SDPWS_SCOPE,
            "G_a is not in this calculation; read it from Tables 4.3A to 4.3E. For unblocked panels take that of studs at 24 in and nails at 6 in and 12 in.",
            "The value is the elastic one. For an earthquake multiply it as ASCE 7 says before you compare it with the allowed story drift.",
            "The rules on height over length and the shear strength are in J-8204 and J-8206. Strength of the end posts, anchor and plate is not checked.",
        ),
        sources=(
            sdpws2027(
                "4.3.4, 4.3.6.4", "Deflection of shear walls and forces of their tension and compression chords."
            ),
        ),
        related=(
            "mechanical/J-8204",
            "mechanical/J-8205",
            "mechanical/J-8206",
        ),
        formula=_formula,
    )
)
