"""mechanical/T-8104 — temperatures of liquid surface and vapour space in a tank (AP-42, 7.1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import positive
from ._vapour import WEATHER, ap42, celsius, temperatures

CALC_ID = "mechanical/T-8104"
KINDS = {
    "fixed_roof": "uninsulated",
    "fixed_roof_shell_insulated": "shell_insulated",
    "fixed_roof_insulated": "insulated",
    "internal_floating_roof": "internal_floating",
    "external_pontoon_roof": "external_pontoon",
    "external_double_deck": "external_double",
}


def _formula(v, ctx):
    t = temperatures(CALC_ID, v, KINDS[v["tank_type"]], v["shell_height"] / v["diameter"])
    result = {
        "surface_temperature": celsius(t["surface"]),
        "bulk_temperature_used": celsius(t["bulk"]),
        "air_temperature": celsius(t["air"]),
        "surface_rise": (t["surface"] - t["air"]) / 1.8,
    }
    if t["vapor"] is not None:
        result |= {
            "vapor_temperature": celsius(t["vapor"]),
            "vapor_range": t["swing"] / 1.8,
            "surface_maximum": celsius(t["surface"] + 0.25 * t["swing"]),
            "surface_minimum": celsius(t["surface"] - 0.25 * t["swing"]),
        }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Liquid surface and vapour space temperature of a tank (AP-42)",
        version="1.0.0",
        summary="Average temperature of the liquid surface, the liquid bulk and the vapour space of a storage tank from air temperature, sun and paint, with the daily range, for fixed roofs, insulated tanks and floating roofs (AP-42, Section 7.1).",
        keywords=(
            "liquid surface temperature storage tank",
            "average daily vapor temperature range",
            "tank vapor space temperature",
            "solar heating of storage tank paint",
            "AP-42 Equation 1-29",
            "储罐液面温度",
            "储罐气相空间温度",
            "储罐日照升温",
            "储罐涂料太阳能吸收率",
        ),
        inputs=(
            Param("tank_type", "Type of the tank and its insulation.", kind="choice", choices=tuple(KINDS)),
            positive("diameter", "Tank diameter.", "m", "D"),
            positive("shell_height", "Height of the shell.", "m", "H_S"),
            *WEATHER,
        ),
        outputs=(
            Output("surface_temperature", "Average daily temperature of the liquid surface.", "degC", "T_LA"),
            Output("vapor_temperature", "Average temperature of the vapour space.", "degC", "T_V"),
            Output("vapor_range", "Average daily range of the vapour temperature.", "delta_degC", "ΔT_V"),
            Output("surface_maximum", "Average daily maximum of the liquid surface.", "degC", "T_LX"),
            Output("surface_minimum", "Average daily minimum of the liquid surface.", "degC", "T_LN"),
            Output("bulk_temperature_used", "Temperature of the liquid bulk that was used.", "degC", "T_Bu"),
            Output("air_temperature", "Average daily air temperature.", "degC", "T_AA"),
            Output("surface_rise", "Liquid surface above the average air.", "delta_degC", "ΔT_s"),
        ),
        formulas=(
            "T_AA = (T_AX + T_AN)/2, r = H_S/D; T_B = T_AA + 0.003·α_S·I if not given (fixed and internal floating roofs)",
            "fixed roof: T_LA = (0.5 − 0.8/k)·T_AA + (0.5 + 0.8/k)·T_B + (0.021·α_R·I + 0.013·r·α_S·I)/k, k = 4.4·r + 3.8",
            "T_V = ((2.2·r + 1.1)·T_AA + 0.8·T_B + 0.021·α_R·I + 0.013·r·α_S·I)/(2.2·r + 1.9)",
            "ΔT_V = (1 − 0.8/(2.2·r + 1.9))·(T_AX − T_AN) + (0.042·α_R·I + 0.026·r·α_S·I)/(2.2·r + 1.9), T_LX, T_LN = T_LA ± 0.25·ΔT_V",
            "insulated shell: T_LA = 0.3·T_AA + 0.7·T_B + 0.005·α_R·I, T_V = 0.6·T_AA + 0.4·T_B + 0.01·α_R·I, ΔT_V = 0.6·(T_AX − T_AN) + 0.02·α_R·I",
            "internal floating roof: T_LA = ((2.86·r + 1.43)·T_AA + (3.52·r + 3.79)·T_B + 0.027·α_R·I + 0.017·r·α_S·I)/(6.38·r + 5.22)",
            "pontoon roof: T_LA = 0.7·T_AA + 0.3·T_B + 0.008·α_R·I, T_B = T_AA + (0.71·α_R·I + 0.485·r·α_S·I)/(170·r + 57)",
            "double deck: T_LA = 0.3·T_AA + 0.7·T_B + 0.009·α_R·I, T_B = T_AA + (0.39·α_R·I + 0.485·r·α_S·I)/(170·r + 45)",
        ),
        assumptions=(
            "The equations use °R and Btu/(ft²·day). Your units are converted.",
            "Without a given bulk temperature the liquid is taken to be in balance with the air around the tank.",
            "In a tank with an insulated shell and roof, liquid surface and vapour have the temperature of the bulk.",
        ),
        limitations=(
            "The results are averages over a long time, such as a year or a month. They are not the peak on a hot day.",
            "Heated tanks, and tanks that get warm liquid all the time, need a measured bulk temperature.",
            "Absorptance rises as paint gets old and dirty. Use the value for the real condition.",
        ),
        sources=(
            ap42(
                "7.1.3.1.1, Equations 1-6 to 1-11 and 1-29 to 1-36, 7.1.3.2.1, Equations 2-5 to 2-12, Figure 7.1-17",
                "Temperature equations. Checked with worked examples 1, 3 and 4.",
            ),
        ),
        related=("mechanical/T-8103", "mechanical/T-8101", "mechanical/T-8102"),
        formula=_formula,
    )
)
