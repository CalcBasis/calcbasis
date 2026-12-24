"""mechanical/Q-2303 — uncertainty of a pump efficiency test."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ERROR_PROPAGATION, G, scope_error

CALC_ID = "mechanical/Q-2303"


def _formula(v, ctx):
    efficiency = v["density"] * G * v["flow"] / 3600.0 * v["head"] / v["shaft_power"] / 1000.0
    if efficiency >= 1.0:
        raise scope_error(CALC_ID, "the liquid gets more power than the shaft gives.", "Check the readings and units.")
    speed = v["speed_uncertainty"]
    parts = [v[n] ** 2 for n in ("flow_uncertainty", "head_uncertainty", "power_uncertainty", "density_uncertainty")]
    instrument = math.sqrt(sum(parts))
    parts.append((v["coverage_factor"] * v["scatter"]) ** 2 / v["readings"])
    total = math.sqrt(sum(parts))
    if total == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: no uncertainty is given.", hint="Give at least one above zero.")
    if total > 0.2:
        ctx.warn("rough", "Above 20 % the first order rule no longer holds well.")
    if efficiency * (1.0 + total) > 1.0:
        ctx.warn("above_one", "The upper end lies above an efficiency of one: the test says little.")
    return {
        "efficiency": efficiency,
        "efficiency_uncertainty": total,
        "lowest_efficiency": efficiency * (1.0 - total),
        "highest_efficiency": efficiency * (1.0 + total),
        "instrument_part": instrument,
        "scatter_part": math.sqrt(parts[-1]),
        "largest_share": max(parts) / total**2,
        "rated_flow_uncertainty": math.hypot(v["flow_uncertainty"], speed),
        "rated_head_uncertainty": math.hypot(v["head_uncertainty"], 2.0 * speed),
        "rated_power_uncertainty": math.hypot(v["power_uncertainty"], 3.0 * speed),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Uncertainty of a pump efficiency test",
        version="1.0.0",
        summary="Efficiency of a pump from a test and its uncertainty from those of flow, head, power, density and speed and from the scatter of repeated readings, with the uncertainty of flow, head and power at the rated speed.",
        keywords=(
            "pump test uncertainty",
            "efficiency measurement error",
            "error propagation pump test",
            "测量不确定度",
            "泵试验误差",
            "效率不确定度",
            "误差合成",
        ),
        inputs=(
            Param("flow", "Measured flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("head", "Measured head.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param("shaft_power", "Measured shaft power.", unit="kW", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "flow_uncertainty",
                "Relative uncertainty of the flow, as 0.01 for 1 %.",
                symbol="u_Q",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param("head_uncertainty", "Relative uncertainty of the head.", symbol="u_H", hard_min=0.0, hard_max=1.0),
            Param("power_uncertainty", "Relative uncertainty of the power.", symbol="u_P", hard_min=0.0, hard_max=1.0),
            Param(
                "density_uncertainty",
                "Relative uncertainty of the density.",
                symbol="u_ρ",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "speed_uncertainty",
                "Relative uncertainty of the speed.",
                symbol="u_N",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "scatter",
                "Standard deviation of the single readings of the efficiency over their mean.",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="no scatter given",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "readings",
                "Number of readings that were averaged.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one reading",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "coverage_factor",
                "Factor from the standard deviation of the mean to the level of confidence of the other values.",
                symbol="k",
                required=False,
                default=2.0,
                default_reason="about 95 % with many readings",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("efficiency", "Efficiency of the pump.", "1", "η"),
            Output("efficiency_uncertainty", "Relative uncertainty of the efficiency.", "1", "u_η"),
            Output("lowest_efficiency", "Efficiency less its uncertainty.", "1", "η_lo"),
            Output("highest_efficiency", "Efficiency plus its uncertainty.", "1", "η_hi"),
            Output("instrument_part", "Relative uncertainty from the instruments alone.", "1", "u_s"),
            Output("scatter_part", "Relative uncertainty from the scatter alone.", "1", "u_r"),
            Output("largest_share", "Largest single part of the squared uncertainty.", "1", "w"),
            Output("rated_flow_uncertainty", "Relative uncertainty of the flow at the rated speed.", "1", "u_QN"),
            Output("rated_head_uncertainty", "Relative uncertainty of the head at the rated speed.", "1", "u_HN"),
            Output("rated_power_uncertainty", "Relative uncertainty of the power at the rated speed.", "1", "u_PN"),
        ),
        formulas=(
            "η = ρ·g·Q·H/P",
            "u_s = √(u_Q² + u_H² + u_P² + u_ρ²), u_r = k·s/√n",
            "u_η = √(u_s² + u_r²)",
            "u_QN = √(u_Q² + u_N²), u_HN = √(u_H² + 4·u_N²), u_PN = √(u_P² + 9·u_N²)",
        ),
        assumptions=(
            "The errors of the instruments are independent of each other.",
            "All uncertainties have the same level of confidence.",
            "At the rated speed flow, head and power follow the similarity laws; the error of the speed then cancels in the efficiency.",
        ),
        limitations=(
            "With few readings the coverage factor must come from Student's distribution.",
            "The tolerances of an acceptance test are a matter of the contract and its standard, not of this calculation.",
        ),
        sources=(ERROR_PROPAGATION,),
        related=(
            "mechanical/Q-2302",
            "mechanical/Q-1102",
            "mechanical/Q-1202",
        ),
        formula=_formula,
    )
)
