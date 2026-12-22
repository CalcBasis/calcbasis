"""mechanical/T-6002 — sloshing and impulsive period of a tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import DIAMETER, OTHER_EDITIONS, WATER, api650, positive
from ._seismic import LEVEL

CALC_ID = "mechanical/T-6002"


def _formula(v, ctx):
    d, h = v["diameter"], v["liquid_level"]
    coefficient = 0.578 / math.sqrt(math.tanh(3.68 * h / d))
    result = {
        "convective_period": 1.8 * coefficient * math.sqrt(d),
        "sloshing_coefficient": coefficient,
        "level_ratio": h / d,
    }
    given = [v["impulsive_coefficient"], v["shell_thickness"]]
    if (given[0] is None) != (given[1] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the impulsive period needs impulsive_coefficient and shell_thickness together.",
            hint="Leave out both for the sloshing period alone.",
        )
    if given[0] is not None:
        stiffness = math.sqrt(given[1] / d) * math.sqrt(v["elastic_modulus"])
        result["impulsive_period"] = (
            given[0] * h * math.sqrt(WATER * v["specific_gravity"]) / (math.sqrt(2000.0) * stiffness)
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Sloshing and impulsive period of a storage tank",
        version="1.0.0",
        summary="Natural period of the first sloshing wave in a storage tank and of the shell that moves with the liquid.",
        keywords=(
            "sloshing period",
            "convective period",
            "impulsive period",
            "tank natural period",
            "储罐晃动周期",
            "液体晃动周期",
            "对流周期",
            "脉冲周期",
        ),
        inputs=(
            DIAMETER,
            LEVEL,
            positive(
                "impulsive_coefficient",
                "Coefficient C_i, read from Figure E-1 for H/D. Only for the impulsive period.",
                None,
                "C_i",
                required=False,
            ),
            positive(
                "shell_thickness",
                "Equivalent uniform thickness of the shell. Only for the impulsive period.",
                "mm",
                "t_u",
                required=False,
            ),
            positive(
                "specific_gravity",
                "Specific gravity of the liquid, water = 1.",
                None,
                "G",
                required=False,
                default=1.0,
                default_reason="water",
                hard_max=3.0,
            ),
            positive(
                "elastic_modulus",
                "Elastic modulus of the shell.",
                "MPa",
                "E",
                required=False,
                default=200000.0,
                default_reason="carbon steel",
            ),
        ),
        outputs=(
            Output("convective_period", "Period of the first sloshing wave.", "s", "T_C"),
            Output("impulsive_period", "Period of the shell with the liquid that moves with it.", "s", "T_i"),
            Output("sloshing_coefficient", "Sloshing period coefficient.", "1", "K_s"),
            Output("level_ratio", "Liquid level over diameter, to read C_i.", "1", "H/D"),
        ),
        formulas=(
            "K_s = 0.578/√(tanh(3.68·H/D))",
            "T_C = 1.8·K_s·√D, D in m, T_C in s",
            "T_i = C_i·H·√ρ/(√2000·√(t_u/D)·√E), ρ = 1000·G in kg/m³, H and D in m, t_u in mm, E in MPa",
        ),
        assumptions=("The tank is circular, with a flat bottom on the ground. Waves are small.",),
        limitations=(
            OTHER_EDITIONS,
            "The factor 1.8 is rounded; the same formula in US units gives a period 0.6 % longer.",
            "Floating roofs, columns and baffles change the sloshing period.",
        ),
        sources=(api650("Appendix E, E.4.5", "Both periods in SI units."),),
        related=("mechanical/T-6001", "mechanical/T-6003", "mechanical/T-6009"),
        formula=_formula,
    )
)
