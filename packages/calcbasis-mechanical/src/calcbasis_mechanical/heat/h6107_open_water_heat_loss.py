"""mechanical/H-6107 — heat loss of an open water surface."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import _ahtt, fraction, positive, scope_error, temperature
from ._insulation import AMBIENT, CONVECTION, HUMIDITY, LEWIS_SOURCE, PRESSURE, vapor_exchange
from ._radiation import emissive_power

CALC_ID = "mechanical/H-6107"


AHTT_WATER = _ahtt("Table 10.1", "Read for the emissivity 0.96 of water at least 0.1 mm thick.")


def _formula(v, ctx):
    water, air = v["water_temperature"], v["ambient_temperature"]
    if not 0.0 <= water <= 70.0:
        raise scope_error(CALC_ID, "the water has to lie between 0 and 70 °C.", "Check water_temperature.")
    exchange = vapor_exchange(CALC_ID, v, water)
    evaporation = exchange["heat"]
    convection = v["convection_coefficient"] * (water - air)
    radiation = v["emissivity"] * (emissive_power(water) - emissive_power(v["sky_temperature"]))
    lost = evaporation + convection + radiation
    net = lost - v["absorbed_sun"]
    out = {
        "evaporation_flux": 3600.0 * exchange["flux"],
        "evaporation_heat": evaporation,
        "convection_heat": convection,
        "radiation_heat": radiation,
        "net_loss": net,
        "level_drop": 86400.0 * exchange["flux"],
    }
    if min(evaporation, convection, radiation) >= 0.0 and lost > 0.0:
        out["evaporation_share"] = evaporation / lost
    if v["area"] is not None:
        out["heater_power"] = net * v["area"] / 1000.0
        out["makeup_water"] = 86400.0 * exchange["flux"] * v["area"]
    if net < 0.0:
        ctx.warn("warming", "The water takes up more heat than it loses: it warms up.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat loss and evaporation of an open water surface",
        version="1.0.0",
        summary=(
            "Heat an open basin, pool, pond or bath loses to the air by evaporation, convection and radiation to "
            "the sky, with the water that has to be made up and the heater needed."
        ),
        keywords=(
            "pool heat loss evaporation",
            "open tank heat loss",
            "evaporation rate water surface",
            "basin heat loss sky radiation",
            "warm water bath evaporation",
            "敞口水面散热",
            "水面蒸发量",
            "泳池散热",
            "水池蒸发热损失",
            "敞口水槽散热",
        ),
        inputs=(
            temperature("water_temperature", "Temperature of the water surface.", "t_s"),
            AMBIENT,
            HUMIDITY,
            CONVECTION,
            PRESSURE,
            temperature(
                "sky_temperature", "Temperature of the sky or of the walls and ceiling that the water sees.", "t_k"
            ),
            fraction(
                "emissivity",
                "Emissivity of the water.",
                "ε",
                default=0.96,
                default_reason="water at least 0.1 mm deep, from the source",
            ),
            Param(
                "absorbed_sun",
                "Sunlight taken up by the water.",
                unit="W/m**2",
                symbol="q_g",
                hard_min=0.0,
                hard_max=1400.0,
                default=0.0,
                default_reason="night or indoors",
            ),
            positive("area", "Area of the water.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("evaporation_flux", "Water that evaporates; negative when vapour condenses.", "kg/(m**2*h)", "g"),
            Output("evaporation_heat", "Heat of evaporation.", "W/m**2", "q_e"),
            Output("convection_heat", "Heat by convection.", "W/m**2", "q_c"),
            Output("radiation_heat", "Heat by radiation.", "W/m**2", "q_r"),
            Output("net_loss", "Heat loss less the sunlight.", "W/m**2", "q"),
            Output("evaporation_share", "Share of evaporation in the three losses.", "1", "x_e"),
            Output("heater_power", "Heat needed for the whole area.", "kW", "Q"),
            Output("makeup_water", "Water to be made up.", "kg/day", "G"),
            Output("level_drop", "Fall of the level.", "mm/day", "v"),
        ),
        formulas=(
            "g = h_c/(1006 J/(kg·K)·0.847^(2/3))·(m_s − m_a), mass fractions as in mechanical/H-3209",
            "q_e = g·r, r = 2.466 − 0.107·(t_s − 15)/45 MJ/kg",
            "q_c = h_c·(t_s − t_a), q_r = ε·σ·(T_s⁴ − T_k⁴)",
            "q = q_e + q_c + q_r − q_g, x_e = q_e/(q_e + q_c + q_r)",
            "Q = q·A, G = g·A, v = g/(1000 kg/m³)",
        ),
        assumptions=(
            "The surface has the temperature of the water; heat and mass pass through the same boundary layer.",
            "Little vapour in the air: up to 30 % of the pressure at the surface.",
        ),
        limitations=(
            "Splashing, bubbles and swimmers raise the evaporation; a film, floating balls or a cover cut it.",
            (
                "The coefficient of convection governs the result: outdoors take it from the wind speed over the "
                "water, indoors from natural convection of the lighter moist air."
            ),
            "Heat through the bottom and walls comes on top.",
        ),
        sources=(
            LEWIS_SOURCE,
            AHTT_WATER,
        ),
        related=(
            "mechanical/H-3209",
            "mechanical/H-4304",
            "mechanical/H-6106",
            "mechanical/V-9606",
        ),
        formula=_formula,
    )
)
