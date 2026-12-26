"""mechanical/X-6305 — steam stripping of waste water."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import inner_fraction, one_of, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-6305"


STEAM = own(
    "Stripping factor and heat balance of a live steam stripper",
    "Kremser equation for clean steam; the feed is heated by condensing steam.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "stages", "wanted_rest")
    ratio, water = v["steam_ratio"], v["water_flow"]
    s = v["equilibrium_ratio"] * ratio
    if not 1e-6 < s < 1e6:
        raise scope_error(CALC_ID, "the stripping factor is out of any useful range.", "Check K and the steam.")
    one = abs(s - 1.0) < 1e-7
    if name == "stages":
        n = v["stages"]
        power = (n + 1.0) * math.log(s)
        rest = 1.0 / (n + 1.0) if one else 0.0 if power > 600.0 else (s - 1.0) / math.expm1(power)
    else:
        rest = v["wanted_rest"]
        if s <= 1.0 - rest:
            raise scope_error(CALC_ID, "not even endless stages reach this rest.", "Use more steam.")
        n = 1.0 / rest - 1.0 if one else math.log((s - 1.0) / rest + 1.0) / math.log(s) - 1.0
    warm = v["column_temperature"] - v["feed_temperature"]
    if warm < 0.0:
        raise value_error(CALC_ID, "the feed is hotter than the column.", "It would flash; check the temperatures.")
    heating = water * v["heat_capacity"] * warm / v["heat_of_vaporization"]
    if heating > ratio * water:
        ctx.warn("cold_feed", "More steam heats the feed than strips: preheat the feed with the bottoms.")
    return {
        "stripping_factor": s,
        "rest": rest,
        "stages_used": n,
        "enrichment": (1.0 - rest) / ratio,
        "rising_steam": ratio * water,
        "heating_steam": heating,
        "total_steam": ratio * water + heating,
        "least_ratio": (1.0 - rest) / v["equilibrium_ratio"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Steam stripping of waste water: steam, removal and stages",
        version="1.0.0",
        summary=(
            "Removal of a volatile substance from water with live steam in a tray or packed column, the ideal "
            "stages for a wanted content, and the steam including the part that only heats the feed."
        ),
        keywords=(
            "steam stripper wastewater",
            "live steam stripping stages",
            "steam to feed ratio",
            "stripping factor steam",
            "sour water stripper estimate",
            "蒸汽汽提 废水",
            "汽提塔 蒸汽量",
            "汽水比 汽提",
            "汽提 理论板数",
            "废水 有机物 汽提",
        ),
        inputs=(
            positive("water_flow", "Water at the inlet.", "kg/h", "m_W"),
            positive(
                "equilibrium_ratio",
                "Equilibrium ratio y/x of the substance at the temperature of the column.",
                "1",
                "K",
            ),
            positive(
                "steam_ratio", "Steam that rises through the column over water, by mass.", "1", "r_S", hard_max=5.0
            ),
            positive("stages", "Ideal stages; give this or the wanted rest.", "1", "N", required=False, hard_max=200.0),
            inner_fraction(
                "wanted_rest",
                "Content at the outlet over that at the inlet; give this or the stages.",
                "φ_w",
                required=False,
            ),
            temperature("feed_temperature", "Temperature of the water at the inlet.", "t_F"),
            temperature(
                "column_temperature",
                "Boiling temperature of water at the pressure of the column.",
                "t_B",
                default=100.0,
                default_reason="atmospheric pressure",
            ),
            positive(
                "heat_of_vaporization",
                "Heat of vaporization of water at that temperature.",
                "kJ/kg",
                "h_v",
                default=2257.0,
                default_reason="water at 100 °C",
            ),
            positive(
                "heat_capacity",
                "Heat capacity of the water.",
                "kJ/(kg*K)",
                "c_p",
                default=4.2,
                default_reason="water between 20 and 100 °C",
            ),
        ),
        outputs=(
            Output("stripping_factor", "Stripping factor.", "1", "S"),
            Output("rest", "Content at the outlet over that at the inlet.", "1", "φ"),
            Output("stages_used", "Ideal stages.", "1", "N_u"),
            Output("enrichment", "Content of the vapour at the top over that of the feed, by moles.", "1", "e_V"),
            Output("rising_steam", "Steam that rises through the column.", "kg/h", "m_V"),
            Output("heating_steam", "Steam that condenses to heat the feed.", "kg/h", "m_H"),
            Output("total_steam", "Live steam.", "kg/h", "m_S"),
            Output("least_ratio", "Steam ratio that needs endless stages for this rest.", "1", "r_m"),
        ),
        formulas=(
            "S = K·r_S",
            "φ = (S − 1)/[S^(N + 1) − 1], S = 1: 1/(N + 1)",
            "N_u = ln[(S − 1)/φ + 1]/ln S − 1, when φ_w is given",
            "e_V = (1 − φ)/r_S",
            "m_V = r_S·m_W, m_H = m_W·c_p·(t_B − t_F)/h_v, m_S = m_V + m_H",
            "r_m = (1 − φ)/K",
        ),
        assumptions=(
            "The substance is dilute, so K and both flows are constant.",
            "Live steam enters without the substance; steam and water have the same molar mass.",
        ),
        limitations=(
            "K at 100 °C is often ten times and more that at 20 °C: take it at the temperature of the column.",
            (
                "Acids and bases such as hydrogen sulfide and ammonia hold each other in the water: this is only an "
                "estimate for sour water."
            ),
            "A heat exchanger between feed and bottoms saves most of the heating steam.",
        ),
        sources=(STEAM,),
        related=(
            "mechanical/S-4108",
            "mechanical/X-1409",
            "mechanical/X-6302",
            "mechanical/X-6303",
        ),
        formula=_formula,
    )
)
