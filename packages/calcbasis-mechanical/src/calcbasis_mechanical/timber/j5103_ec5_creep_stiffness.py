"""mechanical/J-5103 — creep factor and final stiffness of timber (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, MATERIAL, SERVICE_CLASS, board, en1995

CALC_ID = "mechanical/J-5103"


def _formula(v, ctx):
    creep = board(CALC_ID, v["material"], v["service_class"])[1]
    if v["dries_out"] == "yes":
        creep += 1.0
    if v["joint"] == "yes":
        creep *= 2.0
    share = v["quasi_permanent"] if v["limit_state"] == "ultimate" else 1.0
    ratio = 1.0 / (1.0 + share * creep)
    return {"final_modulus": ratio * v["mean_modulus"], "creep_factor": creep, "stiffness_ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Creep factor and final stiffness of timber (Eurocode 5)",
        version="1.0.0",
        summary="Creep factor k_def of timber, boards and joints, and the final modulus of elasticity, shear modulus or slip modulus after creep.",
        keywords=(
            "creep",
            "kdef",
            "final modulus",
            "long-term stiffness",
            "slip modulus",
            "徐变",
            "变形系数",
            "长期刚度",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            MATERIAL,
            SERVICE_CLASS,
            Param(
                "mean_modulus",
                "Mean modulus of elasticity, shear modulus, or slip modulus over an area.",
                unit="MPa",
                symbol="E_mean",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_state",
                "service: for final deflections. ultimate: for the sharing of forces between parts that creep differently.",
                kind="choice",
                choices=("service", "ultimate"),
                required=False,
                default="service",
                default_reason="final deflections",
            ),
            Param(
                "quasi_permanent",
                "Factor ψ_2 of the load that causes the largest stress; 1 for a permanent load. Used for the ultimate limit state.",
                symbol="ψ_2",
                required=False,
                default=1.0,
                default_reason="a permanent load",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "dries_out",
                "yes: the timber goes in near fibre saturation and dries under load.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="dry timber",
            ),
            Param(
                "joint",
                "yes: slip of a joint between two parts of this material, which creeps twice as much.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a member and not a joint",
            ),
        ),
        outputs=(
            Output("final_modulus", "Final mean modulus.", "MPa", "E_fin"),
            Output("creep_factor", "Creep factor.", "1", "k_def"),
            Output(
                "stiffness_ratio",
                "Final over mean modulus. It holds for the shear modulus and the slip modulus too.",
                "1",
                "r_E",
            ),
        ),
        formulas=(
            "service: E_fin = E_mean/(1 + k_def)",
            "ultimate: E_fin = E_mean/(1 + ψ_2·k_def)",
            "k_def from Table 3.2, + 1.0 if wet timber dries under load, doubled for a joint",
        ),
        assumptions=("The increase for timber that dries out comes before the doubling for a joint.",),
        limitations=(
            EC5_SCOPE,
            "For a joint between two materials use twice the root of the product of their creep factors.",
            "If all parts creep alike, mechanical/J-6411 gives the final deflection without this step.",
        ),
        sources=(en1995("2.3.2.2, 3.1.4, 3.2(4), Table 3.2", "Equations 2.7 to 2.12 and the creep factors."),),
        related=(
            "mechanical/J-6411",
            "mechanical/J-5101",
        ),
        formula=_formula,
    )
)
