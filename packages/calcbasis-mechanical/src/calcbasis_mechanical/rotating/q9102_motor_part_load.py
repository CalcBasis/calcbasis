"""mechanical/Q-9102 — efficiency of a motor at part load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOTOR_LOSSES, scope_error

CALC_ID = "mechanical/Q-9102"


def _formula(v, ctx):
    rated, second = v["rated_power"], v["part_load"]
    full = rated * (1.0 / v["rated_efficiency"] - 1.0)
    part = second * rated * (1.0 / v["part_efficiency"] - 1.0)
    square = (full - part) / (1.0 - second**2)
    constant = full - square
    if square <= 0.0 or constant <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two efficiencies do not fit losses with a constant and a square part.",
            hint="Check part_efficiency and part_load.",
        )
    load = v["shaft_power"] / rated
    if load > 1.5:
        raise scope_error(CALC_ID, "the load is above 150 % of the rating.", "Choose a larger motor.")
    if load > 1.0:
        ctx.warn("overload", "The motor is loaded above its rating.")
    if load < 0.25:
        ctx.warn("low_load", "Below a quarter of the rating the efficiency falls fast: a smaller motor may pay off.")
    losses = constant + square * load**2
    best = math.sqrt(constant / square)
    out = {
        "efficiency": v["shaft_power"] / (v["shaft_power"] + losses),
        "load": load,
        "input_power": v["shaft_power"] + losses,
        "losses": losses,
        "constant_losses": constant,
        "load_losses": square,
        "best_load": best,
        "best_efficiency": best * rated / (best * rated + 2.0 * constant),
    }
    if v["hours"] is not None:
        out["annual_losses"] = losses * v["hours"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Efficiency of a motor at part load",
        version="1.0.0",
        summary="Efficiency, losses and input power of an electric motor at any load from two efficiencies of its data sheet, with the load of the best efficiency and the losses per year.",
        keywords=(
            "motor efficiency",
            "part load",
            "motor losses",
            "best efficiency load",
            "induction motor",
            "IE3",
            "电机效率",
            "部分负荷",
            "电机损耗",
            "负载率",
            "最高效率点",
        ),
        inputs=(
            Param("rated_power", "Rated output.", unit="kW", symbol="P_N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rated_efficiency",
                "Efficiency at full load.",
                symbol="η_N",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
            ),
            Param(
                "part_efficiency",
                "Efficiency at the part load of the data sheet.",
                symbol="η_T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
            ),
            Param(
                "part_load",
                "That part load over the rated output.",
                symbol="x_T",
                required=False,
                default=0.5,
                default_reason="usual second point of a data sheet",
                hard_min=0.1,
                hard_max=0.9,
            ),
            Param(
                "shaft_power",
                "Power that the driven machine takes.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hours",
                "Running hours per year.",
                unit="hour",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("efficiency", "Efficiency at this power.", "1", "η"),
            Output("load", "Load of the motor.", "1", "x"),
            Output("input_power", "Electrical input.", "kW", "P_1"),
            Output("losses", "Losses.", "kW", "P_v"),
            Output("constant_losses", "Losses that do not change with the load.", "kW", "P_0"),
            Output("load_losses", "Losses that grow with the square of the load, at full load.", "kW", "P_L"),
            Output("best_load", "Load with the highest efficiency.", "1", "x_b"),
            Output("best_efficiency", "Efficiency there.", "1", "η_b"),
            Output("annual_losses", "Energy lost per year.", "MWh", "W_v"),
        ),
        formulas=(
            "P_v = P_0 + P_L·x², x = P/P_N",
            "P_0 + P_L = P_N·(1/η_N − 1), P_0 + P_L·x_T² = x_T·P_N·(1/η_T − 1)",
            "η = P/(P + P_v)",
            "x_b = √(P_0/P_L)",
        ),
        assumptions=(
            "Voltage and frequency are those of the data sheet.",
            "The losses of the load grow with the square of the output, so changes of slip and power factor are left out.",
        ),
        limitations=(
            "The model is close between a quarter and full load; near no load use the no-load test of the maker.",
            "A frequency converter adds losses of its own and in the motor.",
            "Efficiencies on a data sheet carry the tolerance of their standard.",
        ),
        sources=(MOTOR_LOSSES,),
        related=(
            "mechanical/Q-9101",
            "mechanical/Q-9106",
            "mechanical/Q-1101",
        ),
        formula=_formula,
    )
)
