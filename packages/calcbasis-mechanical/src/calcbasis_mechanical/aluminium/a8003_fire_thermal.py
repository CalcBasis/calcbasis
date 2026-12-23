"""mechanical/A-8003 — thermal properties of aluminium alloys (EN 1999-1-2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999_fire import DENSITY, EN_FIRE_NOTE, LAST, choice, en1999_fire, positive, specific_heat, temperature

CALC_ID = "mechanical/A-8003"
CONDUCTIVITY = {"3xxx_6xxx": (0.07, 190.0), "5xxx_7xxx": (0.10, 140.0)}


def _formula(v, ctx):
    hot = v["temperature"]
    strain = 0.1e-7 * hot**2 + 22.5e-6 * hot - 4.5e-4
    slope, start = CONDUCTIVITY[v["alloy_series"]]
    conductivity, heat = slope * hot + start, specific_heat(hot)
    out = {
        "thermal_strain": strain,
        "specific_heat": heat,
        "conductivity": conductivity,
        "diffusivity": conductivity / (heat * DENSITY) * 1.0e6,
        "density": DENSITY,
    }
    if v["length"] is not None:
        out["elongation"] = strain * v["length"] * 1.0e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal properties of aluminium alloys (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "Thermal elongation, specific heat, thermal conductivity and density of aluminium alloys between 20 °C "
            "and 500 °C by Eurocode 9 part 1-2."
        ),
        keywords=(
            "aluminium specific heat temperature",
            "aluminum thermal conductivity 6xxx 5xxx",
            "aluminium thermal elongation fire",
            "铝合金 比热 导热系数",
            "铝合金 热伸长 高温",
        ),
        inputs=(
            temperature("temperature", "Temperature of the metal.", hard_max=LAST),
            choice("alloy_series", "Series of the alloy.", *CONDUCTIVITY),
            positive("length", "Length of the member at 20 °C, for its elongation.", "m", "L", required=False),
        ),
        outputs=(
            Output("thermal_strain", "Elongation per length, from 20 °C.", "1", "ε_th"),
            Output("elongation", "Elongation of the member.", "mm", "ΔL"),
            Output("specific_heat", "Specific heat.", "J/(kg*K)", "c_al"),
            Output("conductivity", "Thermal conductivity.", "W/(m*K)", "λ_al"),
            Output("density", "Density, the same at all temperatures.", "kg/m**3", "ρ_al"),
            Output("diffusivity", "Thermal diffusivity.", "mm**2/s", "a_al", intermediate=True),
        ),
        formulas=(
            "ε_th = 0.1·10⁻⁷·θ_al² + 22.5·10⁻⁶·θ_al − 4.5·10⁻⁴, ΔL = ε_th·L",
            "c_al = 0.41·θ_al + 903",
            "λ_al = 0.07·θ_al + 190 (3xxx, 6xxx); λ_al = 0.1·θ_al + 140 (5xxx, 7xxx)",
            "ρ_al = 2700 kg/m³, a_al = λ_al/(c_al·ρ_al)",
        ),
        assumptions=("The member is free to expand and has the same temperature everywhere.",),
        limitations=(
            EN_FIRE_NOTE,
            "At exactly 20 °C the formula for the elongation leaves a rest of 4·10⁻⁶ instead of zero.",
            "These are values for fire design. For the movement of a facade or bridge use the constant expansion "
            "coefficient of the general rules.",
        ),
        sources=(en1999_fire("3.2.2 and 3.3.1", "Density, thermal elongation, specific heat and conductivity."),),
        related=("mechanical/A-8101", "mechanical/G-8406"),
        formula=_formula,
    )
)
