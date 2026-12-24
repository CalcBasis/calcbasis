"""mechanical/R-8405 — Thermal properties of hot concrete and bars (EN 1992-1-2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._fire_en import (
    AGGREGATE,
    SCOPE_FIRE,
    en1992_fire,
    interpolate,
)

CALC_ID = "mechanical/R-8405"


def _formula(v, ctx):
    t, wet = v["temperature"], v["moisture"]
    if t <= 100.0:
        heat = 900.0
    else:
        heat = interpolate(((100.0, 900.0), (200.0, 1000.0), (400.0, 1100.0)), t)
        if t < 200.0:
            peak = interpolate(((0.0, 900.0), (1.5, 1470.0), (3.0, 2020.0)), wet)
            heat = max(heat, interpolate(((115.0, peak), (200.0, 1000.0)), t))
    density = v["density"] * interpolate(((115.0, 1.0), (200.0, 0.98), (400.0, 0.95), (1200.0, 0.88)), t)
    if v["aggregate"] == "siliceous":
        strain = -1.8e-4 + 9e-6 * t + 2.3e-11 * t**3 if t <= 700.0 else 14e-3
    else:
        strain = -1.2e-4 + 6e-6 * t + 1.4e-11 * t**3 if t <= 805.0 else 12e-3
    if t <= 750.0:
        bar = -2.416e-4 + 1.2e-5 * t + 0.4e-8 * t * t
    else:
        bar = 11e-3 if t <= 860.0 else -6.2e-3 + 2e-5 * t
    h = t / 100.0
    low, high = 1.36 - 0.136 * h + 0.0057 * h * h, 2.0 - 0.2451 * h + 0.0107 * h * h
    return {
        "specific_heat": heat,
        "hot_density": density,
        "heat_capacity": heat * density / 1e6,
        "conductivity_low": low,
        "conductivity_high": high,
        "diffusivity": low / (heat * density) * 1e6,
        "concrete_strain": 1000.0 * strain,
        "bar_strain": 1000.0 * bar,
        "tendon_strain": 1000.0 * (-2.016e-4 + 1e-5 * t + 0.4e-8 * t * t),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thermal properties of hot concrete and bars (EN 1992-1-2)",
        version="1.0.0",
        summary="Specific heat, density, conductivity and thermal expansion of concrete, and the expansion of bars and tendons, at a high temperature to EN 1992-1-2, 3.3 and 3.4.",
        keywords=(
            "fire",
            "thermal conductivity",
            "specific heat",
            "thermal elongation",
            "density",
            "concrete",
            "EN 1992-1-2",
            "Eurocode 2",
            "抗火",
            "导热系数",
            "比热容",
            "热膨胀",
            "高温",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature of the concrete, or of the steel for its expansion.",
                unit="degC",
                symbol="θ",
                hard_min=20.0,
                hard_max=1200.0,
            ),
            AGGREGATE,
            Param(
                "density",
                "Density of the concrete at 20 °C.",
                unit="kg/m**3",
                symbol="ρ",
                default=2300.0,
                default_reason="the density of Figure 3.6",
                hard_min=2000.0,
                hard_max=2600.0,
            ),
            Param(
                "moisture",
                "Water in the concrete over its mass.",
                unit="percent",
                symbol="u",
                default=1.5,
                default_reason="a common value indoors",
                hard_min=0.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("specific_heat", "Specific heat.", "J/(kg*K)", "c_p"),
            Output("hot_density", "Density of the hot concrete.", "kg/m**3", "ρ_θ"),
            Output("heat_capacity", "Heat that a cubic metre takes up per kelvin.", "MJ/(m**3*K)", "c_v"),
            Output("conductivity_low", "Lower limit of the thermal conductivity.", "W/(m*K)", "λ_low"),
            Output("conductivity_high", "Upper limit of the thermal conductivity.", "W/(m*K)", "λ_up"),
            Output("diffusivity", "Thermal diffusivity with the lower limit.", "mm**2/s", "a_θ"),
            Output("concrete_strain", "Expansion of the concrete since 20 °C.", "mm/m", "ε_cθ"),
            Output("bar_strain", "Expansion of the bars since 20 °C.", "mm/m", "ε_sθ"),
            Output("tendon_strain", "Expansion of tendons since 20 °C.", "mm/m", "ε_pθ"),
        ),
        formulas=(
            "c_p = 900 up to 100 °C, 900 + (θ − 100) up to 200 °C, 1000 + (θ − 200)/2 up to 400 °C, then 1100 J/(kg·K)",
            "with water: c_p has a peak of 900, 1470 or 2020 at u = 0, 1.5 or 3 % from 100 to 115 °C, then falls to 1000 at 200 °C",
            "ρ_θ/ρ = 1 at 115 °C, 0.98 at 200 °C, 0.95 at 400 °C, 0.88 at 1200 °C, linear between",
            "λ_low = 1.36 − 0.136·θ/100 + 0.0057·(θ/100)²",
            "λ_up = 2 − 0.2451·θ/100 + 0.0107·(θ/100)²",
            "siliceous: ε_cθ = −1.8·10⁻⁴ + 9·10⁻⁶·θ + 2.3·10⁻¹¹·θ³ up to 700 °C, then 0.014",
            "calcareous: ε_cθ = −1.2·10⁻⁴ + 6·10⁻⁶·θ + 1.4·10⁻¹¹·θ³ up to 805 °C, then 0.012",
            "bars: ε_sθ = −2.416·10⁻⁴ + 1.2·10⁻⁵·θ + 0.4·10⁻⁸·θ² up to 750 °C, 0.011 up to 860 °C, then −0.0062 + 2·10⁻⁵·θ",
            "tendons: ε_pθ = −2.016·10⁻⁴ + 10⁻⁵·θ + 0.4·10⁻⁸·θ²",
            "c_v = c_p·ρ_θ, a_θ = λ_low/c_v",
        ),
        assumptions=(
            "The heat that boils off the water is inside the peak of the specific heat.",
            "At the start of the peak, with no water, the larger of the two curves of the code is used. They differ by less than 2 %.",
        ),
        limitations=(
            SCOPE_FIRE,
            "For normal concrete with siliceous or calcareous aggregate while it heats up. The values are not for lightweight concrete.",
            "The conductivity to use lies between the two limits and is set by the National Annex. The temperature charts in Annex A of the code go with the lower limit.",
        ),
        sources=(
            en1992_fire("3.3.1 to 3.3.3", "Concrete."),
            en1992_fire("3.4", "Expansion of bars and tendons."),
        ),
        related=(
            "mechanical/R-8404",
            "mechanical/R-8406",
            "mechanical/G-8406",
        ),
        formula=_formula,
    )
)
