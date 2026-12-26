"""mechanical/J-5101 — design strength of timber (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DURATION, DURATIONS, EC5_SCOPE, MATERIAL, SERVICE_CLASS, board, en1995, scope_error

CALC_ID = "mechanical/J-5101"


def _formula(v, ctx):
    row, _, factor = board(CALC_ID, v["material"], v["service_class"])
    k_mod = row[DURATIONS.index(v["load_duration"])]
    if k_mod is None:
        raise scope_error(
            CALC_ID, "this board may carry only short loads in service class 2.", "Choose another board for this load."
        )
    if v["material_factor"] is not None:
        factor = v["material_factor"]
    return {
        "design_strength": k_mod * v["increase"] * v["characteristic_strength"] / factor,
        "modification_factor": k_mod,
        "material_factor_used": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of timber (Eurocode 5)",
        version="1.0.0",
        summary="Design strength of timber and wood-based boards from the characteristic strength, load duration, service class and partial factor.",
        keywords=(
            "design strength",
            "kmod",
            "load duration",
            "service class",
            "partial factor",
            "glulam",
            "OSB",
            "木材设计强度",
            "荷载持续时间",
            "使用环境等级",
            "Eurocode 5",
            "EN 1995",
            "timber",
            "wood",
            "欧标木结构",
        ),
        inputs=(
            Param(
                "characteristic_strength",
                "Characteristic strength of the class, for any kind of stress.",
                unit="MPa",
                symbol="f_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            MATERIAL,
            SERVICE_CLASS,
            DURATION,
            Param(
                "increase",
                "Product of the size factor and the system factor, from mechanical/J-5102.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="no increase",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "material_factor",
                "Partial factor of the National Annex, or 1.0 for an accident, in place of the recommended one.",
                symbol="γ_M",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("design_strength", "Design strength.", "MPa", "f_d"),
            Output("modification_factor", "Factor for load duration and moisture.", "1", "k_mod"),
            Output("material_factor_used", "Partial factor.", "1", "γ_M,u"),
        ),
        formulas=(
            "f_d = k_mod·k·f_k/γ_M",
            "k_mod from Table 3.1, γ_M from Table 2.3",
        ),
        assumptions=("The shortest load in the combination sets the factor for all of it.",),
        limitations=(
            EC5_SCOPE,
            "Check every combination: self-weight alone can govern, since its factor is the lowest.",
            "For a joint between two materials take the root of the product of their factors.",
        ),
        sources=(en1995("2.4.1, 3.1.3, Tables 2.3 and 3.1", "Equation 2.14 and both tables."),),
        related=(
            "mechanical/J-5102",
            "mechanical/J-5103",
            "mechanical/J-6403",
            "mechanical/J-6406",
        ),
        formula=_formula,
    )
)
