"""mechanical/H-5013 — surface coefficient of insulation to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, positive, scope_error, temperature
from ._gb50264 import FIXED_COEFFICIENT, gb50264, missing, still_convection, wind_convection

CALC_ID = "mechanical/H-5013"


FILM = gb50264(
    "Clauses 5.8.4, 5.8.9 and 5.9.4",
    "Read for the equations of radiation, of convection without wind and with wind, for the fixed coefficient of burn "
    "protection and condensation, for the two equations of cold insulation, and for the emissivities named in the input.",
)


def _formula(v, ctx):
    wind, purpose = v["wind_speed"], v["purpose"]
    surface, air = v["surface_temperature"], v["ambient_temperature"]
    if purpose == "hot":
        names = ("outer_diameter", "surface_temperature", "ambient_temperature", "emissivity")
        if any(v[n] is None for n in names):
            raise missing(CALC_ID, f"hot insulation needs {', '.join(names)}.", "Give all of them.")
        if surface <= air:
            raise scope_error(CALC_ID, "the surface is not warmer than the air.", "Check the temperatures.")
        radiation = 5.669 * v["emissivity"] * _fourth(surface, air)
        diameter = v["outer_diameter"] / 1000.0
        convection = still_convection(diameter, surface, air) if wind == 0.0 else wind_convection(diameter, wind)
        out = {
            "surface_coefficient": radiation + convection,
            "radiation_coefficient": radiation,
            "convection_coefficient": convection,
            "wind_size": wind * diameter,
        }
        if 0.0 < wind < 1.0 and still_convection(diameter, surface, air) > convection:
            ctx.warn("light_wind", "In this light wind natural convection alone would give a larger coefficient.")
    elif purpose in ("burns", "condensation"):
        out = {"surface_coefficient": FIXED_COEFFICIENT}
    else:
        root = math.sqrt(wind)
        out = {"surface_coefficient": 7.0 + 3.5 * root if purpose == "cold_row" else 11.63 + 7.0 * root}
    if surface is not None and air is not None:
        out["surface_flux"] = out["surface_coefficient"] * (surface - air)
    return out


def _fourth(surface, air):
    """Difference of the fourth powers over that of the temperatures, in units of 100 K."""
    a, b = (273.0 + surface) / 100.0, (273.0 + air) / 100.0
    return (a + b) * (a * a + b * b) / 100.0


register(
    Calculation(
        id=CALC_ID,
        name="Surface coefficient of hot and cold insulation (GB 50264)",
        version="1.0.0",
        summary=(
            "Surface coefficient of convection and radiation of an insulated pipe after GB 50264-2013: from "
            "emissivity, size, temperatures and wind for hot insulation, from the wind alone for the economic "
            "thickness of cold insulation, or the fixed value for burns and condensation."
        ),
        keywords=(
            "GB 50264 surface heat transfer coefficient",
            "insulation outer surface coefficient wind",
            "radiation coefficient jacket emissivity",
            "保温结构表面换热系数",
            "保冷结构表面换热系数",
            "表面放热系数",
            "金属保护层 黑度 换热系数",
            "有风 对流换热系数",
            "GB 50264 5.8.4",
            "GB 50264 5.9.4",
        ),
        inputs=(
            Param(
                "purpose",
                "hot: heat loss, economic thickness and freezing of hot insulation; burns: protection of people; condensation: also the permitted cold loss; cold_row and cold_single: economic thickness of cold insulation on pipes side by side and on a single pipe.",
                kind="choice",
                choices=("hot", "burns", "condensation", "cold_row", "cold_single"),
            ),
            Param(
                "wind_speed",
                "Yearly mean speed of the wind; 0 indoors. For freezing the mean of the most frequent wind in winter.",
                unit="m/s",
                symbol="W",
                hard_min=0.0,
                hard_max=60.0,
                default=0.0,
                default_reason="indoors",
            ),
            positive(
                "outer_diameter",
                "Outer diameter of the insulation, of the outer layer when there are two.",
                "mm",
                "D_1",
                required=False,
            ),
            temperature("surface_temperature", "Temperature of the outer surface.", "T_s", required=False),
            temperature("ambient_temperature", "Temperature of the air.", "T_a", required=False),
            fraction(
                "emissivity",
                "Emissivity of the jacket. The code gives 0.15 to 0.30 for aluminium, 0.20 to 0.40 for stainless steel, 0.23 to 0.27 for bright galvanised sheet.",
                "ε",
                required=False,
            ),
        ),
        outputs=(
            Output("surface_coefficient", "Surface coefficient.", "W/(m**2*K)", "α_s"),
            Output("radiation_coefficient", "Part of the radiation.", "W/(m**2*K)", "α_r"),
            Output("convection_coefficient", "Part of the convection.", "W/(m**2*K)", "α_c"),
            Output("wind_size", "Wind speed times diameter, which chooses the equation.", "m**2/s", "W_D"),
            Output("surface_flux", "Heat flow per outer area at these temperatures.", "W/m**2", "Q"),
        ),
        formulas=(
            "hot: α_s = α_r + α_c",
            "α_r = 5.669·ε/(T_s − T_a)·{[(273 + T_s)/100]^4 − [(273 + T_a)/100]^4}",
            "W = 0: α_c = 26.4/√[297 + 0.5·(T_s + T_a)]·[(T_s − T_a)/D_1]^0.25",
            "W·D_1 ≤ 0.8 m²/s: α_c = 0.08/D_1 + 4.2·W^0.618/D_1^0.382",
            "W·D_1 > 0.8 m²/s: α_c = 4.53·W^0.805/D_1^0.195",
            "burns, condensation: α_s = 8.141",
            "cold_row: α_s = 7 + 3.5·√W; cold_single: α_s = 11.63 + 7·√W",
            "W_D = W·D_1, Q = α_s·(T_s − T_a)",
        ),
        assumptions=(
            "D_1 is in m in the equations and coefficients in W/(m²·K).",
            "The surroundings that the surface sees have the temperature of the air.",
        ),
        limitations=(
            (
                "The coefficient depends on the surface temperature, which depends on the thickness: repeat with the "
                "result of mechanical/H-5012 until both agree."
            ),
            (
                "Below about 1 m/s the wind and the natural convection both count; the code uses the wind alone, and "
                "the smaller of both is on the safe side for the surface temperature."
            ),
            "Dust, paint and corrosion raise the emissivity of a metal jacket: a shiny one runs hotter.",
            "The equations are for round insulation; for a flat wall enter a large diameter.",
        ),
        sources=(FILM,),
        related=(
            "mechanical/H-5012",
            "mechanical/H-5001",
            "mechanical/H-3007",
            "mechanical/H-4008",
            "mechanical/H-5105",
        ),
        formula=_formula,
    )
)
