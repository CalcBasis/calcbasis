"""mechanical/N-9004 — fill height of a cooling tower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_EXAMPLES, NPTEL_TOWER, NPTEL_WATER, PSYCHROLIB, WATER_HEAT, bisect, saturated_enthalpy
from ._tower import AIR, COLD, HOT, STEPS, characteristic, check_water, crossing, driving_force, inlet_air

CALC_ID = "mechanical/N-9004"


def _formula(v, ctx):
    hot, cold = v["hot_water_temperature"], v["cold_water_temperature"]
    _, _, h1, pressure = inlet_air(CALC_ID, v, ctx)
    check_water(CALC_ID, hot, cold, h1, pressure)
    air, mass = v["air_loading"], v["mass_coefficient"]
    ratio = v["water_loading"] / air
    if min(driving_force(hot, cold, h1, ratio, pressure)) <= 1e-9:
        raise crossing(CALC_ID)
    span = hot - cold
    if v["water_film_coefficient"] is None:
        units = ratio * characteristic(hot, cold, h1, ratio, pressure)
    else:
        tie = 3600.0 * v["water_film_coefficient"] / mass
        total = 0.0
        for i in range(STEPS + 1):
            t = cold + i * span / STEPS
            h = h1 + ratio * WATER_HEAT * (t - cold)
            surface = bisect(lambda x, t=t, h=h: saturated_enthalpy(x, pressure) - h - tie * (t - x), -20.0, t)
            weight = 1.0 if i in (0, STEPS) else 4.0 if i % 2 else 2.0
            total += weight / (saturated_enthalpy(surface, pressure) - h)
        units = ratio * WATER_HEAT * span / STEPS / 3.0 * total
    height = air / mass
    return {
        "fill_height": units * height * (1.0 + v["margin"]),
        "transfer_units": units,
        "unit_height": height,
        "water_air_ratio": ratio,
        "merkel_number": units / ratio,
        "outlet_enthalpy": h1 + ratio * WATER_HEAT * span,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Fill height of a cooling tower",
        version="1.0.0",
        summary=(
            "Height of the fill of a counterflow cooling tower as the height of a transfer unit times their "
            "number, with an overall coefficient or with separate coefficients of the air and the water film."
        ),
        keywords=(
            "cooling tower fill height",
            "packing height",
            "height of a transfer unit",
            "HTU NTU cooling tower",
            "volumetric mass transfer coefficient",
            "tie line",
            "冷却塔填料高度",
            "传质单元高度",
            "传质单元数",
            "容积散质系数",
        ),
        inputs=(
            HOT,
            COLD,
            *AIR,
            Param(
                "water_loading",
                "Water per plan area and time.",
                unit="kg/(m**2*h)",
                symbol="L_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_loading",
                "Dry air per plan area and time.",
                unit="kg/(m**2*h)",
                symbol="G_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_coefficient",
                "Volumetric mass transfer coefficient of the fill, per difference of humidity: overall, or of the air film if the water film is given.",
                unit="kg/(m**3*h)",
                symbol="K_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_film_coefficient",
                "Volumetric heat transfer coefficient of the water film. Leave it out with an overall coefficient.",
                unit="kW/(m**3*K)",
                symbol="h_La",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "margin",
                "Share added to the height.",
                unit="1",
                symbol="s_m",
                hard_min=0.0,
                hard_max=2.0,
                default=0.0,
                default_reason="no margin",
            ),
        ),
        outputs=(
            Output("fill_height", "Height of the fill, with the margin.", "m", "Z_f"),
            Output("transfer_units", "Number of transfer units.", "1", "N_G"),
            Output("unit_height", "Height of one transfer unit.", "m", "H_G"),
            Output("water_air_ratio", "Ratio of water to air.", "1", "λ"),
            Output(
                "merkel_number",
                "Tower characteristic KaV/L of the height without margin, with the coefficient given.",
                "1",
                "M_e",
            ),
            Output("outlet_enthalpy", "Enthalpy of the leaving air per kg of dry air.", "kJ/kg", "h_2"),
        ),
        formulas=(
            "λ = L_a/G_a, h_2 = h_1 + 4.186·λ·(T_h − T_c)",
            "H_G = G_a/K_a",
            "N_G = ∫_{h_1}^{h_2} dh/(h_i − h)",
            "h_i = h_s(T) (overall coefficient)",
            "h_i = h_s(T_i), (h_i − h)/(T − T_i) = 3600·h_La/K_a (water film)",
            "Z_f = N_G·H_G·(1 + s_m)",
            "M_e = N_G/λ",
        ),
        assumptions=(
            "Counterflow of water and air, with one state of each across the tower.",
            (
                "With an overall coefficient the surface has the temperature of the water; with the water film the "
                "temperature T_i of the surface follows from the tie line."
            ),
            "The evaporated water is left out of the balance; water has 4.186 kJ/(kg·K).",
            "The integral is worked out by Simpson’s rule in 200 steps.",
        ),
        limitations=(
            ("The coefficients belong to one fill and change with both loadings. Take them from tests of the maker."),
            "The rain zone below the fill and the spray above it cool as well and are not counted.",
        ),
        sources=(
            NPTEL_TOWER,
            NPTEL_WATER,
            NPTEL_EXAMPLES,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-9002",
            "mechanical/N-9003",
            "mechanical/N-9005",
        ),
        formula=_formula,
    )
)
