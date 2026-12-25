"""mechanical/D-1106 — heat that evaporates bound water."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    CLAUSIUS_CLAPEYRON,
    CORN_DRYING,
    IF97,
    latent_heat,
    positive,
    vapor_pressure,
)

CALC_ID = "mechanical/D-1106"

BTU_PER_LB = 2.326  # kJ/kg


def _formula(v, ctx):
    t, x = v["temperature"], v["moisture"]
    if v["method"] == "corn":
        pure = (1094.0 - 0.57 * (1.8 * t + 32.0)) * BTU_PER_LB
        ratio = 1.0 + 4.35 * math.exp(-28.25 * x)
        if not 0.10 / 0.90 - 1e-9 <= x <= 0.15 / 0.85 + 1e-9:
            ctx.warn("outside_data", "The relation was measured on corn of 10 to 15 % moisture on wet basis.")
    else:
        pure = latent_heat(t)
        exponent = v["constant_k"] * (100.0 * x) ** v["constant_n"]
        y = exponent * (t + v["constant_c"])
        # d ln φ / dt at constant moisture, for φ = 1 − exp(−y)
        rise = exponent / math.expm1(y) if y < 700.0 else 0.0
        slope = (math.log(vapor_pressure(t + 0.01)) - math.log(vapor_pressure(t - 0.01))) / 0.02
        ratio = 1.0 + rise / slope
        if -math.expm1(-y) < 0.1:
            ctx.warn(
                "outside_data",
                "The air in balance is drier than 10 %, where the equation of the grain is not reliable.",
            )
    return {
        "heat_of_vaporization": pure * ratio,
        "pure_water_heat": pure,
        "heat_ratio": ratio,
        "binding_heat": pure * (ratio - 1.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat of vaporization of bound water",
        version="1.0.0",
        summary=(
            "Heat that evaporates water from a moist solid such as grain, which is higher than that of free water "
            "when the solid is nearly dry."
        ),
        keywords=(
            "latent heat of grain moisture",
            "isosteric heat of sorption",
            "bound water",
            "heat of desorption",
            "corn drying heat",
            "结合水汽化潜热",
            "等量吸附热",
            "粮食水分蒸发潜热",
            "解吸热",
        ),
        inputs=(
            Param(
                "method",
                "corn uses the relation measured on corn; isotherm derives the heat from the modified Henderson equation.",
                kind="choice",
                choices=("corn", "isotherm"),
                required=False,
                default="corn",
                default_reason="measured directly",
            ),
            Param("temperature", "Temperature of the solid.", unit="degC", symbol="t", hard_min=0.02, hard_max=150.0),
            positive("moisture", "Moisture, kg of water per kg of dry solid.", "1", "X", hard_max=2.0),
            positive(
                "constant_k",
                "Constant K of the modified Henderson equation, with the temperature in °C and the moisture in percent of the dry mass.",
                "1",
                "K_H",
                required=False,
                default=6.876e-05,
                default_reason="shelled corn",
            ),
            Param(
                "constant_n",
                "Its exponent N.",
                unit="1",
                symbol="N_H",
                required=False,
                default=2.0,
                default_reason="shelled corn",
                hard_min=0.5,
                hard_max=10.0,
            ),
            Param(
                "constant_c",
                "Its temperature C, added to the temperature.",
                unit="delta_degC",
                symbol="C_H",
                hard_min=0.0,
                hard_max=500.0,
                required=False,
                default=45.5555555555556,
                default_reason="shelled corn",
            ),
        ),
        outputs=(
            Output("heat_of_vaporization", "Heat that evaporates the water of the solid.", "kJ/kg", "r_b"),
            Output("pure_water_heat", "That of free water.", "kJ/kg", "r_0"),
            Output("heat_ratio", "The first over the second.", "1", "R_r"),
            Output("binding_heat", "Additional heat because the water is bound.", "kJ/kg", "Δr"),
        ),
        formulas=(
            "corn: r_0 = 2.326·[1094 − 0.57·(1.8·t + 32)], R_r = 1 + 4.35·exp(−28.25·X)",
            "isotherm: φ = 1 − exp(−y), y = K_H·(t + C_H)·(100·X)^N_H, R_r = 1 + (∂ln φ/∂t)/(d ln p_s/dt)",
            "∂ln φ/∂t = (y/(t + C_H))/(e^y − 1), at constant moisture",
            "r_b = r_0·R_r, Δr = r_b − r_0",
        ),
        assumptions=(
            ("The vapour is an ideal gas and its volume is much larger than that of the liquid (Clausius-Clapeyron)."),
            ("The default constants of the isotherm belong to shelled corn."),
        ),
        limitations=(
            (
                "The two methods differ by several percent, since a small error of an isotherm gives a large one "
                "of its slope."
            ),
            ("The relation for corn was fitted between 10 and 15 % moisture on wet basis."),
        ),
        sources=(
            CORN_DRYING,
            CLAUSIUS_CLAPEYRON,
            IF97,
        ),
        related=(
            "mechanical/D-1103",
            "mechanical/D-1107",
            "mechanical/D-4101",
            "mechanical/D-4306",
        ),
        formula=_formula,
    )
)
