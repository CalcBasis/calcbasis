"""mechanical/X-1001 — vapour pressure and boiling point from the Antoine equation."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import R_GAS, ZERO, one_of, positive, temperature

CALC_ID = "mechanical/X-1001"


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "temperature", "pressure")
    fluid = antoine(CALC_ID, v)
    if name == "temperature":
        t, p = v["temperature"], fluid.pressure(v["temperature"])
    else:
        t, p = fluid.temperature(v["pressure"]), v["pressure"]
    low, high = v["valid_from"], v["valid_to"]
    if (low is not None and t < low - 1e-9) or (high is not None and t > high + 1e-9):
        ctx.warn("outside_fit", "The temperature lies outside the range for which the constants were fitted.")
    rate = fluid.slope(t)
    return {
        "vapor_pressure": p,
        "boiling_temperature": t,
        "slope": p * rate,
        "boiling_shift": 1.0 / (p * rate),
        "heat_of_vaporization": R_GAS * (t + ZERO) ** 2 * rate / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vapour pressure and boiling point from Antoine constants",
        version="1.0.0",
        summary=(
            "Vapour pressure at a temperature, boiling point at a pressure, and the slope and heat of "
            "vaporization that belong to them, from Antoine constants in any of the usual sets of units."
        ),
        keywords=(
            "Antoine equation",
            "vapour pressure of a pure liquid",
            "boiling point at pressure",
            "saturation pressure solvent",
            "boiling temperature under vacuum",
            "Clausius-Clapeyron slope",
            "安托因方程",
            "饱和蒸气压",
            "沸点计算",
            "减压沸点",
            "溶剂蒸气压",
            "安托尼方程",
        ),
        inputs=(
            *constants(),
            *BASIS,
            temperature("temperature", "Temperature at which the vapour pressure is wanted.", "t", required=False),
            positive("pressure", "Absolute pressure at which the boiling point is wanted.", "kPa", "p", required=False),
            temperature(
                "valid_from", "Lowest temperature for which the constants were fitted.", "t_min", required=False
            ),
            temperature(
                "valid_to", "Highest temperature for which the constants were fitted.", "t_max", required=False
            ),
        ),
        outputs=(
            Output("vapor_pressure", "Vapour pressure at the given temperature, or the given pressure.", "kPa", "p_s"),
            Output(
                "boiling_temperature", "Boiling point at the given pressure, or the given temperature.", "degC", "t_s"
            ),
            Output("slope", "Rise of the vapour pressure per kelvin at this point.", "kPa/K", "p_t"),
            Output("boiling_shift", "Rise of the boiling point per kPa at this point.", "K/kPa", "t_p"),
            Output(
                "heat_of_vaporization",
                "Molar heat of vaporization that the slope gives for an ideal vapour.",
                "kJ/mol",
                "H_v",
            ),
        ),
        formulas=(
            "log p_s = A − B/(T + C), with log, p_s and T in the units of the constants",
            "T = B/(A − log p_s) − C",
            "p_t = p_s·k·B/(T + C)², k = ln 10 or 1",
            "t_p = 1/p_t",
            "H_v = R·T_K²·p_t/p_s",
        ),
        assumptions=(
            (
                "The constants belong to the chosen units: the same substance has quite different numbers for mmHg, "
                "kPa and bar, and for °C and K."
            ),
            "The heat of vaporization takes the vapour as an ideal gas and leaves out the volume of the liquid.",
        ),
        limitations=(
            "Outside the range of the fit the equation can be far off, most of all near the critical point.",
            (
                "Some tables write the equation with a minus sign before C or with another logarithm: check the "
                "result with a known boiling point."
            ),
            "For water mechanical/D-1002 needs no constants.",
        ),
        sources=(ANTOINE,),
        related=(
            "mechanical/X-1004",
            "mechanical/X-1401",
            "mechanical/D-1002",
            "mechanical/P-122",
        ),
        formula=_formula,
    )
)
