"""mechanical/A-8002 — modulus of elasticity of hot aluminium (EN 1999-1-2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999_fire import EN_FIRE_NOTE, MODULUS, TWO_HOURS, en1999_fire, interpolate, temperature

CALC_ID = "mechanical/A-8002"


def _formula(v, ctx):
    hot = interpolate(v["temperature"], *MODULUS)
    return {"hot_modulus": hot, "modulus_factor": hot / MODULUS[1][0]}


register(
    Calculation(
        id=CALC_ID,
        name="Modulus of elasticity of aluminium in fire (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "Modulus of elasticity of hot aluminium alloys between 20 °C and 550 °C by Eurocode 9 part 1-2. The same "
            "values hold for all alloys."
        ),
        keywords=(
            "aluminium modulus of elasticity high temperature",
            "aluminum Young's modulus fire",
            "stiffness of hot aluminium",
            "铝合金 高温 弹性模量",
            "EN 1999-1-2 弹性模量 折减",
        ),
        inputs=(temperature("temperature", "Temperature of the metal."),),
        outputs=(
            Output("hot_modulus", "Modulus of elasticity at the temperature.", "MPa", "E_θ"),
            Output("modulus_factor", "Share of the value at room temperature.", "1", "k_E"),
        ),
        formulas=(
            "E_θ from table 2: 70000 at 20 °C, 69300 at 50, 67900 at 100, 65100 at 150, 60200 at 200 °C",
            "E_θ = 54600 at 250, 47600 at 300, 37800 at 350, 28000 at 400 and 0 at 550 °C, linear in between",
            "k_E = E_θ/70000",
        ),
        assumptions=(TWO_HOURS,),
        limitations=(
            EN_FIRE_NOTE,
            "Creep is not part of the modulus. The column check in fire allows for it with the factor 1.2 (A-8204).",
        ),
        sources=(en1999_fire("3.2.1(4), table 2", "Modulus of elasticity after two hours of heating."),),
        related=("mechanical/A-8001", "mechanical/A-8204"),
        formula=_formula,
    )
)
