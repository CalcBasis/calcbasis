"""mechanical/Y-9101 — cost per part from fixed, setup and variable cost."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_COST, need, scope_error

CALC_ID = "mechanical/Y-9101"


def _formula(v, ctx):
    setup = 0.0
    if v["setup_cost"] > 0.0:
        need(CALC_ID, v, ("batch_size",), "a setup cost")
        setup = v["setup_cost"] / v["batch_size"]
    variable = v["material_cost"] + v["hour_rate"] * v["piece_time"] / 60.0 + v["other_cost"]
    fixed = v["fixed_cost"] / v["total_parts"]
    unit = fixed + setup + variable
    out = {
        "unit_cost": unit,
        "fixed_per_part": fixed,
        "setup_per_part": setup,
        "variable_cost": variable,
        "total_cost": unit * v["total_parts"],
    }
    if v["target_cost"] is not None:
        left = v["target_cost"] - variable - setup
        if left <= 0.0:
            raise scope_error(CALC_ID, "setup and variable cost alone reach the target.", "Lower them or the target.")
        parts = v["fixed_cost"] / left
        if not parts <= 1e15:
            raise scope_error(CALC_ID, "the target is reached only by an endless number.", "Raise target_cost.")
        out["parts_for_target"] = max(1, math.ceil(parts - 1e-9))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cost per part from fixed, setup and variable cost",
        version="1.0.0",
        summary="Cost per part from tooling spread over all parts, setup spread over a batch and the variable cost, and the number of parts that reaches a target cost.",
        keywords=(
            "unit cost",
            "fixed cost",
            "variable cost",
            "tooling cost",
            "batch size",
            "单件成本",
            "固定成本",
            "变动成本",
            "模具分摊",
            "批量",
        ),
        inputs=(
            Param("fixed_cost", "Cost paid once, such as tooling and programming.", symbol="F", hard_min=0.0),
            Param("total_parts", "Parts over which it is spread.", symbol="N", hard_min=1.0, whole=True),
            Param(
                "setup_cost",
                "Cost of one setup.",
                symbol="K_s",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param("batch_size", "Parts per batch.", symbol="N_b", required=False, hard_min=1.0, whole=True),
            Param(
                "material_cost",
                "Material per part.",
                symbol="k_m",
                required=False,
                default=0.0,
                default_reason="part of other_cost",
                hard_min=0.0,
            ),
            Param(
                "hour_rate",
                "Machine and labour per hour.",
                symbol="k_h",
                required=False,
                default=0.0,
                default_reason="part of other_cost",
                hard_min=0.0,
            ),
            Param(
                "piece_time",
                "Time per part.",
                unit="min",
                symbol="T_p",
                required=False,
                default=0.0,
                default_reason="no time counted",
                hard_min=0.0,
            ),
            Param(
                "other_cost",
                "Other cost per part.",
                symbol="k_o",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "target_cost",
                "Cost per part wanted, to get the number of parts.",
                symbol="k_z",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("unit_cost", "Cost per part.", "1", "k"),
            Output("fixed_per_part", "Fixed cost per part.", "1", "k_F"),
            Output("setup_per_part", "Setup per part.", "1", "k_R"),
            Output("variable_cost", "Variable cost per part.", "1", "k_V"),
            Output("total_cost", "Cost of all parts.", "1", "K"),
            Output("parts_for_target", "Parts needed for the target cost.", "1", "N_z"),
        ),
        formulas=(
            "k = F/N + K_s/N_b + k_V",
            "k_V = k_m + k_h·T_p + k_o",
            "N_z = F/(k_z − k_V − K_s/N_b)",
        ),
        assumptions=(
            "All money is in one currency.",
            "The variable cost does not change with the number.",
        ),
        limitations=(
            "Overhead, interest and profit are not included unless they are in the rates.",
            "The tool must last for all parts; add a new tool when it does not.",
        ),
        sources=(MIT_COST,),
        related=(
            "mechanical/Y-9102",
            "mechanical/Y-9103",
            "mechanical/Y-9001",
            "mechanical/Y-9105",
        ),
        formula=_formula,
    )
)
