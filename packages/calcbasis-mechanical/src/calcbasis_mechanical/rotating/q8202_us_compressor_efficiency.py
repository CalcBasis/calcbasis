"""mechanical/Q-8202 — least efficiency of air compressors in the United States (10 CFR 431.345)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DOE_COMPRESSORS, scope_error

CALC_ID = "mechanical/Q-8202"


CFM = 0.0283168466  # m³/min in one cubic foot per minute
HP = 0.745699872  # kW
PSI = 6.894757293  # kPa


def _formula(v, ctx):
    flow = v["flow"] / CFM
    if not 75.0 <= v["full_load_pressure"] / PSI <= 200.0:
        raise scope_error(
            CALC_ID,
            "the rule covers 75 to 200 psi gauge (517 to 1379 kPa) at full load.",
            "Other pressures have no limit.",
        )
    by_flow = 35.0 <= flow <= 1250.0
    by_power = (
        v["motor_power"] is not None
        and 10.0 <= v["motor_power"] / HP * (1.0 + 1e-6)
        and v["motor_power"] / HP <= 200.0 * (1.0 + 1e-6)
    )
    if not (by_flow or by_power):
        raise scope_error(
            CALC_ID,
            "the rule covers 35 to 1250 cfm (0.99 to 35.4 m³/min) or motors of 10 to 200 hp.",
            "Give the nominal motor power when only this is in the range.",
        )
    x = math.log(0.4719 * flow)
    fixed, liquid = v["speed_control"] == "fixed", v["cooling"] == "liquid"
    if fixed:
        reference = -0.00928 * x * x + 0.13911 * x + 0.27110
    else:
        reference = -0.01549 * x * x + 0.21573 * x + 0.00905
    if not 0.0 < reference < 1.0:
        raise scope_error(
            CALC_ID, "the reference curve gives no efficiency for this flow.", "Check the flow and its unit."
        )
    d = -10.0 if not fixed and not liquid else -15.0
    least = reference + (1.0 - reference) * d / 100.0 + (0.02349 if liquid else 0.0)
    out = {"least_efficiency": least, "reference_efficiency": reference, "loss_factor": d}
    if v["package_efficiency"] is not None:
        out["margin"] = v["package_efficiency"] - least
        if out["margin"] < 0.0:
            ctx.warn("below_limit", "The efficiency is below the limit of the rule.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least efficiency of air compressors in the United States (10 CFR 431.345)",
        version="1.0.0",
        summary="Least package isentropic efficiency that the US Department of Energy asks of lubricated rotary air compressors, by cooling and speed control, from the actual volume flow at full load, and the check of a given efficiency.",
        keywords=(
            "package isentropic efficiency",
            "DOE compressor standard",
            "10 CFR 431",
            "air compressor efficiency regulation",
            "空压机能效",
            "等熵效率",
            "美国能源部",
            "整机等熵效率",
        ),
        inputs=(
            Param(
                "flow",
                "Actual volume flow at full load.",
                unit="m**3/min",
                symbol="V_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cooling", "How the compressor is cooled.", kind="choice", choices=("air", "liquid")),
            Param("speed_control", "Fixed or variable speed.", kind="choice", choices=("fixed", "variable")),
            Param(
                "full_load_pressure",
                "Gauge pressure at full load.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motor_power",
                "Nominal power of the motor, needed when the flow is outside the range of the rule.",
                unit="kW",
                symbol="P_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "package_efficiency",
                "Package isentropic efficiency to check: at full load with fixed speed, at part load with variable speed.",
                symbol="η_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("least_efficiency", "Least package isentropic efficiency.", "1", "η_std"),
            Output("reference_efficiency", "Value of the reference curve.", "1", "η_reg"),
            Output("loss_factor", "Loss factor d of the class in percent.", "1", "d"),
            Output("margin", "Efficiency given less the least one.", "1", "Δη"),
        ),
        formulas=(
            "fixed: η_reg = −0.00928·x² + 0.13911·x + 0.27110, x = ln(0.4719·V_1), V_1 in cfm",
            "variable: η_reg = −0.01549·x² + 0.21573·x + 0.00905",
            "η_std = a + η_reg + (1 − η_reg)·d/100, a = 0.02349 with liquid cooling",
        ),
        assumptions=(
            "The compressor is a lubricated rotary one for air, driven by a three-phase motor, and not a liquid ring machine.",
            "The efficiency is found with the test procedure of the rule.",
        ),
        limitations=(
            "Reciprocating, oil-free and centrifugal compressors have no limit in this rule.",
            "Machines designed and tested to API 619 are left out.",
            "The rule can change; check the current text before you rely on it.",
        ),
        sources=(DOE_COMPRESSORS,),
        related=(
            "mechanical/Q-8101",
            "mechanical/F-9307",
            "mechanical/Q-7002",
        ),
        formula=_formula,
    )
)
