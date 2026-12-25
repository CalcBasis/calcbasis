"""mechanical/H-9006 — conductivity integral of solids at low temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._cryogenic import (
    INTEGRAL,
    MATERIAL,
    NIST_SOLIDS,
    conductivity,
    conductivity_integral,
    has_heat,
    heat_integral,
    kelvin,
    need_material,
    specific_heat,
)

CALC_ID = "mechanical/H-9006"


def _formula(v, ctx):
    name, cold, warm = v["material"], v["cold_temperature"], v["warm_temperature"]
    need_material(CALC_ID, ctx, name, cold, warm)
    total = conductivity_integral(name, cold, warm)
    out = {
        "conductivity_integral": total,
        "mean_conductivity": total / (warm - cold),
        "cold_conductivity": conductivity(name, cold),
        "warm_conductivity": conductivity(name, warm),
    }
    if has_heat(name, cold):
        heat = heat_integral(name, cold, warm)
        out["heat_content"] = heat / 1000.0
        out["mean_specific_heat"] = heat / (warm - cold)
        out["cold_specific_heat"] = specific_heat(name, cold)
        out["warm_specific_heat"] = specific_heat(name, warm)
    else:
        ctx.warn("no_specific_heat", "The source has no specific heat for this material and range.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conductivity and heat of solids at low temperature, with their integrals",
        version="1.0.0",
        summary=(
            "Thermal conductivity and specific heat of steels, aluminium alloys, copper, titanium, G-10, nylon "
            "and PTFE between 4 K and room temperature, their integrals between two temperatures and the mean "
            "values for hand calculations."
        ),
        keywords=(
            "thermal conductivity integral",
            "cryogenic material properties",
            "conductivity of stainless steel at 77 K",
            "G-10 thermal conductivity cryogenic",
            "copper RRR 100 conductivity",
            "specific heat low temperature",
            "导热系数积分",
            "低温材料导热系数",
            "不锈钢低温导热",
            "玻璃钢低温导热系数",
            "低温比热",
            "材料低温物性",
        ),
        inputs=(
            MATERIAL,
            kelvin("cold_temperature", "Temperature of the cold end.", "T_c"),
            kelvin("warm_temperature", "Temperature of the warm end.", "T_h"),
        ),
        outputs=(
            Output("conductivity_integral", "Integral of the conductivity between the two temperatures.", "W/m", "I"),
            Output("mean_conductivity", "Mean conductivity: integral over the difference.", "W/(m*K)", "k_m"),
            Output("cold_conductivity", "Conductivity at the cold end.", "W/(m*K)", "k_c"),
            Output("warm_conductivity", "Conductivity at the warm end.", "W/(m*K)", "k_h"),
            Output("heat_content", "Heat taken up between the two temperatures.", "kJ/kg", "Δh"),
            Output("mean_specific_heat", "Mean specific heat.", "J/(kg*K)", "c_m"),
            Output("cold_specific_heat", "Specific heat at the cold end.", "J/(kg*K)", "c_c"),
            Output("warm_specific_heat", "Specific heat at the warm end.", "J/(kg*K)", "c_h"),
        ),
        formulas=(
            "log₁₀ y = a + b·x + c·x² + … + i·x⁸, x = log₁₀(T/K), y = k or c_p",
            "Copper: log₁₀ k = (a + c·T^0.5 + e·T + g·T^1.5 + i·T²)/(1 + b·T^0.5 + d·T + f·T^1.5 + h·T²)",
            "I = ∫k·dT, k_m = I/(T_h − T_c), Q = A/L·I",
            "Δh = ∫c_p·dT, c_m = Δh/(T_h − T_c)",
        ),
        assumptions=(
            "Coefficients and ranges are those of the NIST pages.",
            "Up to 320 K the value at the end of the data near 300 K is kept, with a warning.",
        ),
        limitations=(
            (
                "Copper: valid for a residual resistance ratio of 100. Below 60 K other grades differ by a factor of "
                "ten."
            ),
            (
                "The fits deviate from the data by 0.5 % to 5 % in the conductivity and by up to 5 % in the specific "
                "heat (copper: 10 %); single batches deviate more."
            ),
            (
                "The specific heat is left out where the source has none for the range: Invar, Inconel 718, "
                "Ti-6Al-4V, 316 below 50 K, 9 % nickel steel below 60 K."
            ),
        ),
        sources=(
            NIST_SOLIDS,
            INTEGRAL,
        ),
        related=(
            "mechanical/H-9007",
            "mechanical/H-9009",
            "mechanical/H-9010",
            "mechanical/H-1004",
        ),
        formula=_formula,
    )
)
