"""mechanical/J-8304 — cross-laminated timber wall in compression (NDS)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_SCOPE, nds2024, nds_stability

CALC_ID = "mechanical/J-8304"


def _formula(v, ctx):
    height, stiffness = v["height"], v["effective_stiffness"]
    shear, length = (11.8, height) if v["ends"] == "pinned" else (47.4, height / 2.0)
    apparent = stiffness / (1.0 + shear * stiffness / (v["shear_stiffness"] * height**2))
    least = v["stiffness_factor"] * apparent * (1.0 - 1.645 * v["variation"]) * 1.03 / 1.66
    buckling = 1000.0 * math.pi**2 * least / (length**2 * v["parallel_area"])
    strength = v["compressive_strength"]
    factor = nds_stability(buckling / strength, 0.9)
    capacity = factor * strength * v["parallel_area"] / 1000.0
    if v["load"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The wall is not strong enough.")
    return {
        "utilization": v["load"] / capacity,
        "capacity": capacity,
        "stability_factor": factor,
        "buckling_stress": buckling,
        "apparent_stiffness": apparent,
        "least_stiffness": least,
        "stress": 1000.0 * v["load"] / v["parallel_area"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross-laminated timber wall in compression (NDS)",
        version="1.0.0",
        summary="Buckling and design load of a cross-laminated timber wall from its effective stiffness, with the loss of stiffness from shear and only the upright layers in compression.",
        keywords=(
            "CLT wall",
            "cross-laminated timber",
            "column stability factor",
            "apparent stiffness",
            "effective stiffness",
            "正交胶合木",
            "受压墙",
            "有效刚度",
            "CLT",
            "NDS",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "height",
                "Height of the wall between its supports.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_stiffness",
                "Effective bending stiffness of one metre of the panel in the upright direction, from its maker.",
                unit="kN*m**2/m",
                symbol="EI_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_stiffness",
                "Effective shear stiffness of one metre of the panel, from its maker.",
                unit="kN/m",
                symbol="GA_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "parallel_area",
                "Area of the upright layers of one metre of the panel.",
                unit="mm**2/m",
                symbol="A_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength of the upright layers with all factors but C_P.",
                unit="MPa",
                symbol="F_c*",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load",
                "Axial load on one metre of the wall.",
                unit="kN/m",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ends",
                "Ends of the wall: pinned with K_s = 11.8, or fixed with K_s = 47.4 and half of the height as buckling length.",
                kind="choice",
                choices=("pinned", "fixed"),
                required=False,
                default="pinned",
                default_reason="walls on floors",
            ),
            Param(
                "variation",
                "Coefficient of variation of the modulus.",
                symbol="COV_E",
                required=False,
                default=0.1,
                default_reason="glued laminated timber, Table F1",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "stiffness_factor",
                "Product of the factors for the least stiffness, for LRFD 1.76·0.85 = 1.50.",
                symbol="k_E",
                required=False,
                default=1.0,
                default_reason="ASD, dry and not hot",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Design load of one metre of the wall.", "kN/m", "P_a"),
            Output("stability_factor", "Column stability factor.", "1", "C_P"),
            Output("buckling_stress", "Buckling stress with its safety.", "MPa", "F_cE"),
            Output("apparent_stiffness", "Bending stiffness with the loss from shear.", "kN*m**2/m", "EI_a"),
            Output("least_stiffness", "Least stiffness for buckling.", "kN*m**2/m", "EI_m"),
            Output("stress", "Compression in the upright layers.", "MPa", "f_c"),
        ),
        formulas=(
            "EI_a = EI_e/(1 + K_s·EI_e/(GA_e·H²))",
            "EI_m = k_E·EI_a·(1 - 1.645·COV_E)·1.03/1.66",
            "F_cE = π²·EI_m/(l_e²·A_p), l_e = H or H/2",
            "C_P = (1 + α)/(2c) - √(((1 + α)/(2c))² - α/c), α = F_cE/F_c*, c = 0.9",
            "P_a = C_P·F_c*·A_p",
        ),
        assumptions=(
            "The load acts in the middle of the wall and is spread evenly.",
            "Only the upright layers carry compression along the grain.",
            "The least stiffness follows equation D-4 of the NDS, the 5 % value of the modulus with a safety of 1.66.",
        ),
        limitations=(
            NDS_SCOPE,
            "GB 50005 gives no rule for cross-laminated walls in compression, so this follows NDS chapters 3 and 10.",
            "Loads off the middle, wind and floors on one side add bending: check both together (mechanical/J-6704).",
            "Fixed ends are rare in platform building. Use them only with a proof.",
            "Take off openings and check the piers beside them with their full load.",
        ),
        sources=(
            nds2024(
                "3.7.1, 10.3.7, 10.4.1 and Appendices D and F",
                "Equations 3.7-1, 10.4-1 and D-4, shear factors of Table 10.4.1.1 for buckling.",
            ),
        ),
        related=(
            "mechanical/J-6703",
            "mechanical/J-6704",
            "mechanical/J-8301",
            "mechanical/J-8208",
        ),
        formula=_formula,
    )
)
