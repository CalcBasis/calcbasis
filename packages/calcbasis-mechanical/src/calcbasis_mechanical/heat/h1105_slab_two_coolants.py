"""mechanical/H-1105 — plate with a heat source and different cooling on its two sides."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import AHTT_SOURCE_SLAB, FOURIER, coefficient, positive, temperature

CALC_ID = "mechanical/H-1105"


def _formula(v, ctx):
    k, source, depth = v["conductivity"], v["heat_source"], v["thickness"] / 1000.0
    film_1, film_2 = (1.0 / v[n] if v[n] is not None else 0.0 for n in ("coefficient_1", "coefficient_2"))
    released = source * depth
    push = v["temperature_2"] - v["temperature_1"]
    flux_1 = (push + released * depth / (2.0 * k) + released * film_2) / (film_1 + depth / k + film_2)
    flux_2 = released - flux_1
    surface_1 = v["temperature_1"] + flux_1 * film_1
    x = min(max(flux_1 / source, 0.0), depth)
    if min(flux_1, flux_2) < 0.0:
        ctx.warn("heat_enters", "Heat flows in through one side: that coolant is hotter than its surface.")
    return {
        "highest_temperature": surface_1 + (flux_1 - source * x / 2.0) * x / k,
        "hottest_position": 1000.0 * x,
        "surface_1": surface_1,
        "surface_2": v["temperature_2"] + flux_2 * film_2,
        "flux_1": flux_1,
        "flux_2": flux_2,
        "released_heat": released,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plate with a heat source and different cooling on its two sides",
        version="1.0.0",
        summary=(
            "Where the hottest plane of a heat releasing plate lies and how the heat splits between its two faces "
            "when their coolants or surface coefficients differ."
        ),
        keywords=(
            "asymmetric cooling heat generation",
            "slab heat source two sides",
            "hottest plane position",
            "heat split between faces",
            "两侧不同冷却",
            "不对称冷却平板",
            "发热平板散热分配",
            "最高温度位置",
        ),
        inputs=(
            positive("thickness", "Thickness of the plate.", "mm", "L"),
            positive("heat_source", "Heat released per volume.", "W/m**3", "q_v"),
            positive("conductivity", "Thermal conductivity.", "W/(m*K)", "k"),
            temperature(
                "temperature_1",
                "Temperature on side 1: of the coolant when its coefficient is given, else of the surface.",
                "t_1",
            ),
            temperature(
                "temperature_2",
                "Temperature on side 2: of the coolant when its coefficient is given, else of the surface.",
                "t_2",
            ),
            coefficient("coefficient_1", "Surface coefficient on side 1.", "h_1", required=False),
            coefficient("coefficient_2", "Surface coefficient on side 2.", "h_2", required=False),
        ),
        outputs=(
            Output("highest_temperature", "Highest temperature in the plate.", "degC", "t_m"),
            Output("hottest_position", "Distance of the hottest plane from side 1.", "mm", "x_m"),
            Output("surface_1", "Surface temperature on side 1.", "degC", "t_s1"),
            Output("surface_2", "Surface temperature on side 2.", "degC", "t_s2"),
            Output("flux_1", "Heat flux that leaves through side 1, negative when heat enters.", "W/m**2", "q_1"),
            Output("flux_2", "Heat flux that leaves through side 2, negative when heat enters.", "W/m**2", "q_2"),
            Output("released_heat", "Heat released per area of the plate.", "W/m**2", "q_g"),
        ),
        formulas=(
            "q_g = q_v·L",
            "q_1 = (t_2 − t_1 + q_g·L/(2·k) + q_g/h_2)/(1/h_1 + L/k + 1/h_2), q_2 = q_g − q_1",
            "t_s1 = t_1 + q_1/h_1, t_s2 = t_2 + q_2/h_2",
            "x_m = q_1/q_v, held between 0 and L",
            "t_m = t_s1 + q_1·x_m/k − q_v·x_m²/(2·k)",
        ),
        assumptions=("Steady state, the same heat source everywhere, heat flow through the thickness only.",),
        limitations=("When heat enters through one face the hottest plane is that face itself.",),
        sources=(
            AHTT_SOURCE_SLAB,
            FOURIER,
        ),
        related=(
            "mechanical/H-1101",
            "mechanical/H-1001",
        ),
        formula=_formula,
    )
)
