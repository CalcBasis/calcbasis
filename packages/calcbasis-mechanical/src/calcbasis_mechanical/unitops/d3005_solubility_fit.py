"""mechanical/D-3005 — solubility between two measured temperatures."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import VANT_HOFF, one_of, positive, scope_error

CALC_ID = "mechanical/D-3005"


def _formula(v, ctx):
    t1, t2 = v["temperature_1"] + 273.15, v["temperature_2"] + 273.15
    s1, s2 = v["solubility_1"], v["solubility_2"]
    if abs(t1 - t2) < 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two measured temperatures must lie at least 1 °C apart.",
            hint="A wide distance gives a better fit.",
        )
    slope = math.log(s2 / s1) / (1.0 / t1 - 1.0 / t2)  # K
    if one_of(CALC_ID, v, ("temperature", "wanted_solubility")) == "temperature":
        t = v["temperature"] + 273.15
        power = slope * (1.0 / t1 - 1.0 / t)
        if abs(power) > 200.0:
            raise scope_error(CALC_ID, "the two points give an impossibly steep curve.", "Check the measured data.")
        s = s1 * math.exp(power)
    else:
        s = v["wanted_solubility"]
        inverse = 1.0 / t1 - math.log(s / s1) / slope if slope else 0.0
        if inverse <= 1.0 / 673.15 or inverse >= 1.0 / 173.15:
            raise scope_error(
                CALC_ID,
                "the solubility is not reached between -100 and 400 °C.",
                "Check the measured data or the wanted value.",
            )
        t = 1.0 / inverse
    low, high = min(t1, t2), max(t1, t2)
    if not low - 1e-9 <= t <= high + 1e-9:
        ctx.warn(
            "extrapolated", "The temperature lies outside the two measured points: the curve is less certain there."
        )
    return {
        "solubility": s,
        "solution_temperature": t - 273.15,
        "enthalpy_of_solution": 8.314463 * slope / 1000.0,
        "fit_slope": slope,
        "fit_constant": math.log(s1) + slope / t1,
        "solubility_slope": s * slope / t**2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solubility at another temperature from two measured points",
        version="1.0.0",
        summary=(
            "Solubility at any temperature near two measured points, or the temperature for a wanted solubility, "
            "by a straight line of its logarithm over the inverse temperature, with the heat of solution that the "
            "line implies."
        ),
        keywords=(
            "solubility curve",
            "van't Hoff plot",
            "solubility temperature",
            "solubility interpolation",
            "enthalpy of solution",
            "溶解度曲线",
            "溶解度拟合",
            "范特霍夫",
            "溶解度与温度",
            "溶解热",
        ),
        inputs=(
            Param(
                "temperature_1",
                "First measured temperature.",
                unit="degC",
                symbol="t_1",
                hard_min=-100.0,
                hard_max=400.0,
            ),
            positive("solubility_1", "Solubility there, kg per kg of solvent.", "1", "s_1"),
            Param(
                "temperature_2",
                "Second measured temperature.",
                unit="degC",
                symbol="t_2",
                hard_min=-100.0,
                hard_max=400.0,
            ),
            positive("solubility_2", "Solubility there, kg per kg of solvent.", "1", "s_2"),
            Param(
                "temperature",
                "Temperature at which the solubility is wanted. Give this or the solubility.",
                unit="degC",
                symbol="t_g",
                required=False,
                hard_min=-100.0,
                hard_max=400.0,
            ),
            positive(
                "wanted_solubility", "Solubility for which the temperature is wanted.", "1", "s_g", required=False
            ),
        ),
        outputs=(
            Output("solubility", "Solubility, kg per kg of solvent.", "1", "s"),
            Output("solution_temperature", "Temperature that belongs to it.", "degC", "t"),
            Output("enthalpy_of_solution", "Heat of solution that the line implies.", "kJ/mol", "H_s"),
            Output("fit_slope", "Slope of the line.", "K", "B_s"),
            Output("fit_constant", "Constant of the line.", "1", "A_s"),
            Output("solubility_slope", "Rise of the solubility per °C.", "1/K", "s_t"),
        ),
        formulas=(
            "B_s = ln(s_2/s_1)/(1/T_1 − 1/T_2), T = t + 273.15",
            "A_s = ln s_1 + B_s/T_1",
            "ln s = A_s − B_s/T",
            "H_s = 0.008314463·B_s",
            "s_t = s·B_s/T²",
        ),
        assumptions=(("The heat of solution is the same over the range, and one solid form is stable."),),
        limitations=(
            ("A hydrate that changes its form bends the curve sharply: fit each form by itself."),
            (
                "The heat of solution is an apparent value, exact only for a weak and ideal solution of a "
                "substance that does not split into ions."
            ),
        ),
        sources=(VANT_HOFF,),
        related=(
            "mechanical/D-3001",
            "mechanical/D-3006",
            "mechanical/D-3304",
        ),
        formula=_formula,
    )
)
