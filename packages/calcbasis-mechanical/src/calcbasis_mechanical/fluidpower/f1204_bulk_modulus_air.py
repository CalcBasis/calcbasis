"""mechanical/F-1204 — effective bulk modulus of oil with undissolved air."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, pressure
from ._oil import ATMOSPHERE, EXPONENT, GHOLIZADEH, oil_modulus

CALC_ID = "mechanical/F-1204"


def _formula(v, ctx):
    modulus, x0, n, patm = v["bulk_modulus"], v["air_fraction"], v["polytropic_exponent"], v["atmospheric_pressure"]
    absolute = v["working_pressure"] + patm
    oil = (1.0 - x0) * (1.0 - v["working_pressure"] / 10.0 / modulus)
    if oil <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure is as high as the bulk modulus; a constant modulus does not hold there.",
            hint="Check the units of working_pressure and bulk_modulus.",
        )
    air = x0 * (patm / absolute) ** (1.0 / n)
    total = oil + air
    gas_modulus = n * absolute / 10.0
    effective = total / (oil / modulus + air / gas_modulus)
    return {
        "effective_bulk_modulus": effective,
        "modulus_ratio": effective / modulus,
        "air_fraction_at_pressure": air / total,
        "gas_modulus": gas_modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective bulk modulus of hydraulic oil with entrained air",
        version="1.0.0",
        summary=(
            "Tangent bulk modulus of a mixture of oil and undissolved air at the working pressure. The air is "
            "compressed from its volume at atmospheric pressure with a polytropic law, and the compliances of oil "
            "and air are added. One percent of air makes oil many times softer at low pressure and matters little "
            "at high pressure."
        ),
        keywords=(
            "bulk modulus",
            "effective bulk modulus",
            "entrained air",
            "free air",
            "aeration",
            "oil stiffness",
            "spongy",
            "体积弹性模量",
            "有效体积弹性模量",
            "含气量",
            "混入空气",
        ),
        inputs=(
            oil_modulus("Bulk modulus of the oil without air."),
            Param(
                "air_fraction",
                "Volume of undissolved air at atmospheric pressure over the total volume, for example 1 %.",
                symbol="X_0",
                hard_min=0.0,
                hard_max=0.5,
                soft_max=0.1,
                range_reason="more than about 10 % is foam rather than oil",
            ),
            pressure("working_pressure", "Gauge pressure at which the modulus is wanted.", "p"),
            EXPONENT,
            ATMOSPHERE,
        ),
        outputs=(
            Output("effective_bulk_modulus", "Tangent bulk modulus of the mixture.", "MPa", "K_e"),
            Output("modulus_ratio", "Effective modulus over the modulus of the oil.", "1", "k_K"),
            Output("air_fraction_at_pressure", "Volume fraction of the air at the working pressure.", "1", "X", True),
            Output("gas_modulus", "Bulk modulus of the air, n × absolute pressure.", "MPa", "K_g", True),
        ),
        formulas=(
            "V_g = X_0·(p_atm/(p + p_atm))^(1/n), V_l = (1 − X_0)·(1 − p/K)",
            "K_g = n·(p + p_atm)",
            "K_e = (V_l + V_g)/(V_l/K + V_g/K_g)",
            "X = V_g/(V_l + V_g)",
            "k_K = K_e/K",
        ),
        assumptions=(
            "The air stays undissolved. In a real system part of it dissolves as the pressure rises, so the oil is "
            "then stiffer than calculated.",
            "Air is an ideal gas and the container is rigid.",
        ),
        limitations=("The elasticity of pipes and hoses is not included; add it with mechanical/F-1205.",),
        sources=(GHOLIZADEH, MECHANICS),
        related=("mechanical/F-1203", "mechanical/F-1205"),
        formula=_formula,
    )
)
