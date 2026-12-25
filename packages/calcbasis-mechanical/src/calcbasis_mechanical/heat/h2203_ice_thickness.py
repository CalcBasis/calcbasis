"""mechanical/H-2203 — thickness of ice on still water."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, fraction, own, positive
from ._ground import AHTT_ICE, DAY, LATENT_WATER, UFC_COLD, need

CALC_ID = "mechanical/H-2203"


ICE = own(
    "Quasi-steady growth of an ice cover",
    "Derived from the balance of latent heat with conduction through ice, snow and surface in series.",
)


def _formula(v, ctx):
    snow = v["snow_thickness"] / 1000.0
    need(CALC_ID, snow == 0.0 or v["snow_conductivity"], "snow needs snow_conductivity.", "It depends on its density.")
    top = snow / v["snow_conductivity"] if snow else 0.0
    if v["coefficient"] is not None:
        top += 1.0 / v["coefficient"]
    k, latent = v["ice_conductivity"], v["ice_density"] * v["latent_heat"] * 1000.0
    drive = 2.0 * v["freezing_index"] * DAY / (latent * k)
    bare = k * math.sqrt(drive)
    ice = k * drive / (math.sqrt(top**2 + drive) + top)
    out = {"thickness": 1000.0 * ice, "bare_thickness": 1000.0 * bare, "snow_effect": ice / bare, "top_resistance": top}
    if v["field_ratio"] is not None:
        out["expected_thickness"] = 1000.0 * v["field_ratio"] * bare
    if v["wanted_thickness"] is not None:
        x = v["wanted_thickness"] / 1000.0
        out["required_index"] = latent * (x**2 / (2.0 * k) + top * x) / DAY
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thickness of ice on a lake or basin from the freezing index",
        version="1.0.0",
        summary=(
            "Ice that grows on still water in a winter of a given freezing index, bare or under snow, with the "
            "resistance of the surface to the air, and the index needed for a wanted thickness."
        ),
        keywords=(
            "ice thickness freezing degree days",
            "lake ice growth",
            "ice cover thickness snow",
            "Stefan ice growth",
            "reservoir ice thickness",
            "水面结冰厚度",
            "冰层厚度",
            "冻结指数",
            "湖冰厚度",
            "水库结冰",
            "雪盖对冰厚的影响",
        ),
        inputs=(
            positive(
                "freezing_index", "Freezing index of the air for the winter or the time considered.", "K*day", "I"
            ),
            Param(
                "snow_thickness",
                "Mean thickness of the snow on the ice.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                default=0.0,
                default_reason="bare ice",
            ),
            positive("snow_conductivity", "Thermal conductivity of the snow.", "W/(m*K)", "k_s", required=False),
            coefficient(
                "coefficient",
                "Surface coefficient to the air; left out, the top has the temperature of the air.",
                "h",
                required=False,
            ),
            positive(
                "ice_conductivity",
                "Thermal conductivity of the ice.",
                "W/(m*K)",
                "k",
                default=2.215,
                default_reason="ice at 0 °C",
            ),
            positive(
                "ice_density", "Density of the ice.", "kg/m**3", "ρ", default=917.0, default_reason="clear ice at 0 °C"
            ),
            positive("latent_heat", "Latent heat of fusion.", "kJ/kg", "r", default=LATENT_WATER, default_reason="ice"),
            fraction(
                "field_ratio",
                "Observed over ideal thickness, from records of this or a like water.",
                "f",
                required=False,
            ),
            positive("wanted_thickness", "Thickness for which the index is wanted.", "mm", "x_w", required=False),
        ),
        outputs=(
            Output("thickness", "Thickness of the ice without heat from the water.", "mm", "x"),
            Output("bare_thickness", "Thickness without snow and without surface resistance.", "mm", "x_0"),
            Output("expected_thickness", "Thickness with the ratio from records.", "mm", "x_f"),
            Output("snow_effect", "Thickness over that of ice without snow and surface resistance.", "1", "x_r"),
            Output("required_index", "Freezing index for the thickness wanted.", "K*day", "I_w"),
            Output("top_resistance", "Resistance of snow and surface.", "m**2*K/W", "R_s"),
        ),
        formulas=(
            "R_s = d_s/k_s + 1/h",
            "I = ρ·r·(x²/(2·k) + R_s·x), x = k·(√(R_s² + 2·I/(ρ·r·k)) − R_s)",
            "x_0 = √(2·k·I/(ρ·r)), x_r = x/x_0",
            "x_f = f·x_0",
            "I_w = ρ·r·(x_w²/(2·k) + R_s·x_w)",
        ),
        assumptions=(
            "The water below stands at 0 °C and brings no heat to the ice.",
            (
                "The snow lies on the ice from the first day with its mean thickness; the heat stored in ice and snow "
                "is left out."
            ),
        ),
        limitations=(
            (
                "Currents, warm inflow and wind that breaks the ice make it thinner; snow that floods and freezes "
                "makes it thicker."
            ),
            "Do not judge from this whether ice carries people or vehicles: measure it on the spot.",
            "The index of the air is in mechanical/H-2206.",
        ),
        sources=(
            ICE,
            AHTT_ICE,
            UFC_COLD,
        ),
        related=(
            "mechanical/H-2206",
            "mechanical/H-2201",
            "mechanical/H-2204",
        ),
        formula=_formula,
    )
)
