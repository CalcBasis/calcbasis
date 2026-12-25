"""mechanical/H-9004 — evacuated powder and foam insulation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error
from ._convection import simpson

CALC_ID = "mechanical/H-9004"


RATNAKAR = Source(
    title="Effective thermal conductivity of insulation materials for cryogenic LH2 storage tanks: a review",
    publisher="R. R. Ratnakar, Z. Sun and V. Balakotaiah, International Journal of Hydrogen Energy 48",
    year=2023,
    license_status="method_cited",
    section="Equations 49 to 64, figures 9 to 17",
    url="https://www.osti.gov/servlets/purl/2418796",
    note="Read for the form of the equation, the fits for perlite, aerogel and foam, and how the constants change "
    "with temperature.",
)
MEAN = own(
    "Mean conductivity between two temperatures",
    "Derived from Fourier's law with a conductivity that changes with temperature.",
)


def _formula(v, ctx):
    kind, cold, warm = v["material"], v["cold_temperature"] + 273.15, v["warm_temperature"] + 273.15
    if warm <= cold:
        raise scope_error(CALC_ID, "the warm side is not warmer than the cold side.", "Exchange the temperatures.")
    names = ("solid_constant", "radiation_constant", "gas_conductivity", "transition_pressure")
    if kind == "other" and any(v[n] is None for n in names):
        raise CalcError(
            "missing_input", f"{CALC_ID}: another material needs {', '.join(names)}.", hint="Give all four."
        )

    def solid(t):
        if kind == "aerogel":
            return 1.82
        a, b = {"perlite": (0.00252, 7.98e-8), "polyurethane_foam": (0.014, 8.5e-8)}.get(
            kind, (v["solid_constant"], v["radiation_constant"])
        )
        return a * t + b * t**3

    def gas(t, p):
        if kind == "perlite":
            return 1.243 * t**0.587 * p / (p + 0.895 * t)
        if kind == "aerogel":
            return 6.55 * p / (p + 22.43) + 7.55 * p / (p + 46277.3)
        if kind == "polyurethane_foam":
            return 0.10 * t**0.98 * p / (p + 2541.7)
        return v["gas_conductivity"] * math.sqrt(t / 185.0) * p / (p + v["transition_pressure"] * t / 185.0)

    def mean(function):
        return simpson(function, cold, warm, 100) / (warm - cold)

    still = mean(solid)
    part, full = (mean(lambda t, p=p: gas(t, p)) for p in (v["pressure"], 101325.0))
    low, high = 1e-6, 1e6
    for _ in range(60):
        middle = math.sqrt(low * high)
        low, high = (low, middle) if mean(lambda t, p=middle: gas(t, p)) > 0.1 * still else (middle, high)
    if kind == "aerogel" and not 150.0 <= (cold + warm) / 2.0 <= 220.0:
        ctx.warn("temperature_range", "The fit for aerogel holds for a mean temperature near 185 K.")
    if kind == "polyurethane_foam" and (cold < 77.0 or warm > 300.0):
        ctx.warn("temperature_range", "The fit for the foam holds between 78 and 230 K, up to 300 K at low pressure.")
    if kind == "perlite" and warm > 305.0:
        ctx.warn("temperature_range", "The fit for perlite holds up to about 300 K.")
    out = {
        "conductivity": still + part,
        "solid_part": still,
        "gas_part": part,
        "atmospheric_conductivity": still + full,
        "gain": (still + full) / (still + part),
        "good_vacuum": high,
    }
    if v["thickness"] is not None:
        out["heat_flux"] = (still + part) * (warm - cold) / v["thickness"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Perlite, aerogel and foam at low temperature: conductivity against vacuum",
        version="1.0.0",
        summary=(
            "Effective thermal conductivity of perlite powder, aerogel powder, polyurethane foam or a powder of "
            "your own at any gas pressure, averaged between a cold and a warm wall, with the heat flux and the "
            "pressure at which the vacuum starts to pay."
        ),
        keywords=(
            "evacuated perlite conductivity",
            "vacuum powder insulation",
            "aerogel conductivity vacuum",
            "cryogenic tank insulation powder",
            "Knudsen effect gas pressure conductivity",
            "liquid hydrogen tank insulation",
            "真空粉末绝热",
            "珠光砂导热系数",
            "气凝胶真空导热系数",
            "低温储罐绝热",
            "真空度对导热系数的影响",
            "聚氨酯泡沫低温导热系数",
        ),
        inputs=(
            Param(
                "material",
                "Insulation; other with its constants.",
                kind="choice",
                choices=("perlite", "aerogel", "polyurethane_foam", "other"),
            ),
            Param(
                "cold_temperature",
                "Temperature of the cold side.",
                unit="degC",
                symbol="t_c",
                hard_min=-270.0,
                hard_max=100.0,
            ),
            Param(
                "warm_temperature",
                "Temperature of the warm side.",
                unit="degC",
                symbol="t_w",
                hard_min=-270.0,
                hard_max=100.0,
            ),
            Param(
                "pressure",
                "Absolute pressure of the gas in the insulation.",
                unit="Pa",
                symbol="p",
                hard_min=0.0,
                hard_max=1.0e6,
            ),
            positive("thickness", "Thickness of the insulation, for the heat flux.", "mm", "d", required=False),
            Param(
                "solid_constant",
                "Constant of the solid conduction of another material, k = A·T.",
                unit="mW/(m*K**2)",
                symbol="A",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "radiation_constant",
                "Constant of the radiation, k = B·T³.",
                unit="mW/(m*K**4)",
                symbol="B",
                hard_min=0.0,
                required=False,
            ),
            positive(
                "gas_conductivity",
                "Part of the gas at high pressure at 185 K; it grows with the square root of the temperature.",
                "mW/(m*K)",
                "k_g",
                required=False,
            ),
            positive(
                "transition_pressure",
                "Pressure at 185 K at which the gas carries half of it; it grows with the temperature.",
                "Pa",
                "p_t",
                required=False,
            ),
        ),
        outputs=(
            Output("conductivity", "Mean effective conductivity between both sides.", "mW/(m*K)", "k_m"),
            Output(
                "solid_part", "Part of it by solid and radiation, left over in a perfect vacuum.", "mW/(m*K)", "k_v"
            ),
            Output("gas_part", "Part of it by the gas.", "mW/(m*K)", "k_r"),
            Output(
                "atmospheric_conductivity", "Mean conductivity at the pressure of the atmosphere.", "mW/(m*K)", "k_a"
            ),
            Output("gain", "Conductivity at the pressure of the atmosphere over this one.", "1", "N"),
            Output("good_vacuum", "Pressure at which the gas adds a tenth to the part of the solid.", "Pa", "p_g"),
            Output("heat_flux", "Heat flux.", "W/m**2", "q"),
        ),
        formulas=(
            "k = 0.00252·T + 7.98·10⁻⁸·T³ + 1.243·T^0.587·p/(p + 0.895·T) (perlite)",
            "k = 1.82 + 6.55·p/(p + 22.43) + 7.55·p/(p + 46277.3) (aerogel, near 185 K)",
            "k = 0.014·T + 8.5·10⁻⁸·T³ + 0.10·T^0.98·p/(p + 2541.7) (polyurethane foam)",
            "k = A·T + B·T³ + k_g·(T/185)^(1/2)·p/(p + p_t·T/185) (other)",
            "k_m = 1/(T_w − T_c)·∫k dT, k_v = k_m at p = 0, k_r = k_m − k_v",
            "N = k_a/k_m, q = k_m·(T_w − T_c)/d",
        ),
        assumptions=(
            "k in mW/(m·K), T in K, p in Pa. Nitrogen or air is the gas.",
            (
                "The gas pressure is the same everywhere in the insulation, and the gas does not freeze out on the "
                "cold side."
            ),
        ),
        limitations=(
            (
                "Each equation is a fit to one kind of the material: grade, density and packing change the value, for "
                "aerogel by a factor of two. Use the data of the maker where there are any."
            ),
            (
                "The tests behind the fits cover some 80 to 300 K for perlite, a mean of 185 K for aerogel and 78 to "
                "230 K for the foam. Warnings are given outside."
            ),
            (
                "Powder settles and leaves the top bare; supports, necks and pipes add their own heat: see "
                "mechanical/H-9007."
            ),
            "Near a wall at 20 K air and nitrogen freeze, which lowers the pressure in service.",
        ),
        sources=(
            RATNAKAR,
            MEAN,
        ),
        related=(
            "mechanical/H-9001",
            "mechanical/H-9003",
            "mechanical/H-9005",
            "mechanical/H-9007",
            "mechanical/H-9008",
        ),
        formula=_formula,
    )
)
