"""mechanical/N-4006 — flame height and virtual origin of a fire."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NISTIR_5516, missing, scope_error
from ._smoke import CONVECTIVE, FIRE

CALC_ID = "mechanical/N-4006"


def _formula(v, ctx):
    fire = v["heat_release"]
    given = [k for k in ("diameter", "fire_area", "heat_density") if v[k] is not None]
    if not given:
        raise missing(CALC_ID, "the size of the fire is missing.", "Give diameter, fire_area or heat_density.")
    if len(given) > 1:
        raise scope_error(CALC_ID, "the size of the fire is given more than once.", f"Give one of {', '.join(given)}.")
    if v["diameter"] is not None:
        wide = v["diameter"]
    elif v["fire_area"] is not None:
        wide = 2.0 * math.sqrt(v["fire_area"] / math.pi)
    else:
        wide = 2.0 * math.sqrt(fire / (math.pi * v["heat_density"]))
    flame = 0.235 * fire**0.4 - 1.02 * wide
    if flame <= 0.0:
        raise scope_error(
            CALC_ID,
            "the fire is too wide for its heat: it has no closed flame.",
            "The equation holds for fires with more heat release per area.",
        )
    return {
        "flame_height": flame,
        "virtual_origin": 0.083 * fire**0.4 - 1.02 * wide,
        "fire_diameter": wide,
        "density": 4.0 * fire / (math.pi * wide**2),
        "simple_flame_height": 0.166 * (v["convective_fraction"] * fire) ** 0.4,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flame height and virtual origin of a fire (NISTIR 5516)",
        version="1.0.0",
        summary=(
            "Mean height of the flames above a fire and the virtual origin of its plume after Heskestad, from the "
            "heat release rate and the size of the fire or its heat release per area."
        ),
        keywords=(
            "flame height",
            "virtual origin",
            "Heskestad",
            "heat release rate per unit area",
            "effective fire diameter",
            "fire plume",
            "火焰高度",
            "虚拟点源",
            "火源当量直径",
            "单位面积热释放速率",
        ),
        inputs=(
            FIRE,
            Param(
                "diameter",
                "Diameter of the fire.",
                unit="m",
                symbol="D_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "fire_area",
                "Area of the fire, instead of its diameter.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "heat_density",
                "Heat release per area, instead of the size of the fire.",
                unit="kW/m**2",
                symbol="q_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            CONVECTIVE,
        ),
        outputs=(
            Output("flame_height", "Mean height of the flames above the fuel.", "m", "z_f"),
            Output("virtual_origin", "Virtual origin above the top of the fuel; negative below it.", "m", "z_0"),
            Output("fire_diameter", "Diameter of a round fire of the same area.", "m", "D"),
            Output("density", "Heat release per area.", "kW/m**2", "q"),
            Output("simple_flame_height", "Flame height without the size of the fire.", "m", "z_s"),
        ),
        formulas=(
            "D = D_f, or 2·√(A_f/π), or 2·√(Q/(π·q_f))",
            "q = 4·Q/(π·D²)",
            "z_f = 0.235·Q^(2/5) − 1.02·D",
            "z_0 = 0.083·Q^(2/5) − 1.02·D",
            "z_s = 0.166·(χ_c·Q)^(2/5)",
        ),
        assumptions=(
            "Q is in kW and lengths are in m.",
            "The fire burns in the open, away from walls, in air of about 20 °C.",
            "A fire of another shape counts as a circle of the same area.",
        ),
        limitations=(
            "Flames flicker: this is a mean height.",
            "For a wide fire with little heat per area the equation gives no height.",
            (
                "The report gives the equations of NFPA 92B of 1991. The current NFPA 92 has to be bought and was not "
                "compared."
            ),
        ),
        sources=(NISTIR_5516,),
        related=(
            "mechanical/N-4001",
            "mechanical/N-4007",
            "mechanical/N-4002",
        ),
        formula=_formula,
    )
)
