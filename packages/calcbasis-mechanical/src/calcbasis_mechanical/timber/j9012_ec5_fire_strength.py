"""mechanical/J-9012 — design strength of timber in fire (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_FIRE_SCOPE, en1995_fire, missing

CALC_ID = "mechanical/J-9012"


_FRACTILE = {
    "solid": 1.25,
    "glulam": 1.15,
    "lvl": 1.1,
    "joint_wood": 1.15,
    "joint_steel": 1.05,
    "joint_axial": 1.05,
}


def _formula(v, ctx):
    joint = v["material"].startswith("joint")
    if (v["resistance"] is None) if joint else (v["characteristic_value"] is None and v["modulus"] is None):
        raise missing(
            CALC_ID,
            "a joint needs resistance; timber needs characteristic_value or modulus.",
            "Give the characteristic value in the cold.",
        )
    share = _FRACTILE[v["material"]]
    member = 0.0 if joint else v["fire_factor"] * share / v["safety_factor"]
    capacity = v["conversion_factor"] * share * v["resistance"] / v["safety_factor"] if joint else 0.0
    return {
        "fractile_factor": share,
        "design_strength": member * (v["characteristic_value"] or 0.0),
        "design_modulus": member * (v["modulus"] or 0.0),
        "design_resistance": capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of timber in fire (Eurocode 5)",
        version="1.0.0",
        summary="Design strength, modulus of elasticity and connection capacity of timber in fire from the 20 % fractile.",
        keywords=(
            "fire strength",
            "20 % fractile",
            "kfi",
            "k_mod,fi",
            "connection in fire",
            "火灾设计强度",
            "分位值",
            "Eurocode 5",
            "EN 1995-1-2",
            "timber",
            "fire",
            "木结构",
            "抗火",
        ),
        inputs=(
            Param(
                "material",
                "solid timber. glulam: also wood-based panels. lvl. joint_wood: fasteners in shear with side members of wood. joint_steel: with side members of steel. joint_axial: fasteners in pull.",
                kind="choice",
                choices=("solid", "glulam", "lvl", "joint_wood", "joint_steel", "joint_axial"),
            ),
            Param(
                "characteristic_value",
                "Characteristic strength for a member, in MPa.",
                unit="MPa",
                symbol="f_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "5 % fractile of the modulus of elasticity or shear modulus.",
                unit="MPa",
                symbol="E_05",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resistance",
                "Characteristic capacity of a connection in the cold.",
                unit="kN",
                symbol="R_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fire_factor",
                "Factor k_mod,fi for members: 1 with the effective section, else from mechanical/J-9006.",
                symbol="k_mod",
                required=False,
                default=1.0,
                default_reason="reduced section method",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "conversion_factor",
                "Factor η for connections from 6.2.2.1. Needed with resistance.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="no loss, only at the start of the fire",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "safety_factor",
                "Partial factor in fire.",
                symbol="γ_M,fi",
                required=False,
                default=1.0,
                default_reason="recommended",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("fractile_factor", "Factor from the characteristic value to the 20 % fractile.", "1", "k_fi"),
            Output("design_strength", "Design strength in fire, 0 without a characteristic strength.", "MPa", "f_d,fi"),
            Output("design_modulus", "Design modulus in fire, 0 without a modulus.", "MPa", "E_d,fi"),
            Output(
                "design_resistance", "Design capacity of the connection in fire, 0 without a capacity.", "kN", "R_d,fi"
            ),
        ),
        formulas=(
            "f_d,fi = k_mod·k_fi·f_k/γ_M,fi",
            "E_d,fi = k_mod·k_fi·E_05/γ_M,fi",
            "R_d,fi = η·k_fi·R_k/γ_M,fi",
            "k_fi = 1.25 (solid), 1.15 (glulam, panels), 1.1 (LVL)",
            "k_fi = 1.15 (joints with wood sides), 1.05 (steel sides, pull)",
        ),
        assumptions=("Load duration and moisture do not count in fire: k_mod of the cold design is left out.",),
        limitations=(
            EC5_FIRE_SCOPE,
            "The factor η of a connection depends on the time and the kind of joint. Read it from 6.2.2.1; at 1 it only tells the capacity at the start.",
            "Loads in fire are lower than in the cold: use the accidental combination of EN 1990.",
        ),
        sources=(en1995_fire("2.3, Table 2.1", "Equations 2.1 to 2.6."),),
        related=(
            "mechanical/J-9005",
            "mechanical/J-9006",
            "mechanical/J-5101",
        ),
        formula=_formula,
    )
)
