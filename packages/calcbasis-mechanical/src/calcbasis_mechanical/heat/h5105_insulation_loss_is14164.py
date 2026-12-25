"""mechanical/H-5105 — heat loss and surface temperature to IS 14164."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import fraction, layer_table, positive, scope_error, temperature
from ._insulation import AMBIENT

CALC_ID = "mechanical/H-5105"


IS14164 = Source(
    title="IS 14164:2008 Industrial application and finishing of thermal insulation materials at temperatures above "
    "-80 °C and up to 750 °C, code of practice (first revision), with amendment 1 of 2011",
    publisher="Bureau of Indian Standards",
    year=2008,
    license_status="method_cited",
    section="Annex B",
    url="https://law.resource.org/pub/in/bis/S02/is.14164.2008.pdf",
    note="Read for the equations of flat and cylindrical walls and of the two surface coefficients, and for the limit "
    "of 55 °C for the surface in clause B-4.5.",
)
KCAL = 1.163  # W per kcal/h


def _coefficients(surface, air, emissivity, speed, diameter):
    apart = surface - air
    radiation = 4.876e-8 * emissivity * ((surface + 273.0) ** 4 - (air + 273.0) ** 4) / apart
    mean = (surface + air) / 2.0 + 273.15
    convection = 2.71 * 1.15 * (1.0 / (39.37 * diameter)) ** 0.2 * (0.55 / mean) ** 0.181
    convection *= abs(apart) ** 0.266 * 1.8**1.266 * math.sqrt(196.85 * speed / 68.9 + 1.0)
    return KCAL * convection, KCAL * radiation


def _formula(v, ctx):
    hot, air = v["hot_temperature"], v["ambient_temperature"]
    if hot == air:
        raise scope_error(CALC_ID, "both temperatures are the same.", "Check the temperatures.")
    if not (-80.0 <= hot <= 750.0):
        raise scope_error(CALC_ID, "the standard covers -80 to 750 °C.", "Check hot_temperature.")
    outer = v["diameter"]
    parts = []
    for row in v["layers"]:
        if outer is None:
            parts.append((row["thickness"] / 1000.0, row["conductivity"]))
        else:
            grown = outer + 2.0 * row["thickness"]
            parts.append((math.log(grown / outer) / 2000.0, row["conductivity"]))
            outer = grown
    resistance = sum(a / k for a, k in parts) * (outer or 1.0)
    size = 0.6 if outer is None else min(outer / 1000.0, 0.6)

    def balance(share):
        surface = air + share * (hot - air)
        convection, radiation = _coefficients(surface, air, v["emissivity"], v["air_velocity"], size)
        given_off = (convection + radiation) * share
        return given_off - (1.0 - share) / resistance, surface, convection, radiation

    low, high = 0.0, 1.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if middle in (low, high) or air + middle * (hot - air) == air:
            break
        low, high = (middle, high) if balance(middle)[0] < 0.0 else (low, middle)
    _, surface, convection, radiation = balance(high)
    total = convection + radiation
    flux = total * (surface - air)
    if surface > 55.0:
        ctx.warn("hot_surface", "The surface is hotter than the 55 °C to which clause B-4.5 limits it.")
    out = {
        "heat_flux": flux,
        "surface_temperature": surface,
        "convection_coefficient": convection,
        "radiation_coefficient": radiation,
        "total_coefficient": total,
    }
    if outer is not None:
        out["heat_per_length"] = math.pi * outer / 1000.0 * flux
        out["outer_diameter"] = outer
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat loss and surface temperature of insulation (IS 14164)",
        version="1.0.0",
        summary=(
            "Heat flux, surface temperature and surface coefficients of flat or cylindrical insulation of up to "
            "six layers in still air or wind, by the method of Annex B of the Indian code of practice."
        ),
        keywords=(
            "IS 14164 insulation",
            "Indian standard thermal insulation heat loss",
            "insulation surface temperature IS 14164",
            "heat loss calculation Annex B IS 14164",
            "cladding temperature wind",
            "印度标准保温计算",
            "IS 14164 热损失",
            "保温外表面温度 印度标准",
            "印度标准 绝热",
            "多层保温 印度标准",
        ),
        inputs=(
            layer_table("Layers of insulation from the hot side.", max_rows=6),
            positive(
                "diameter",
                "Outer diameter of the bare pipe or vessel; left out for a flat wall.",
                "mm",
                "d_e",
                required=False,
            ),
            temperature("hot_temperature", "Temperature of the hot face of pipe, vessel or wall.", "t_o"),
            AMBIENT,
            fraction("emissivity", "Emissivity of the outer surface.", "ε"),
            Param(
                "air_velocity",
                "Speed of the air.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                soft_max=20.0,
                default=0.0,
                default_reason="still air",
            ),
        ),
        outputs=(
            Output("heat_flux", "Heat flux at the outer surface.", "W/m**2", "Q"),
            Output("surface_temperature", "Temperature of the outer surface.", "degC", "t_s"),
            Output("convection_coefficient", "Coefficient of convection.", "W/(m**2*K)", "h_c"),
            Output("radiation_coefficient", "Coefficient of radiation.", "W/(m**2*K)", "h_r"),
            Output("total_coefficient", "Total surface coefficient.", "W/(m**2*K)", "F"),
            Output("heat_per_length", "Heat flow per length of a cylinder.", "W/m", "Q_L"),
            Output("outer_diameter", "Diameter over the insulation.", "mm", "d_n"),
        ),
        formulas=(
            "flat: Q = (t_o − t_a)/(Σ d_i/k_i + 1/F)",
            (
                "cylinder: Q = (t_o − t_a)/(Σ d_n/(2·k_i)·ln(D_i/D_(i−1)) + 1/F), D_0 = d_e, D_i = D_(i−1) + 2·d_i, "
                "d_n = last D_i, Q_L = π·d_n·Q"
            ),
            "F = h_r + h_c, Q = F·(t_s − t_a)",
            "h_r = 4.876·10⁻⁸·ε·((t_s + 273)⁴ − (t_a + 273)⁴)/(t_s − t_a) kcal/(m²·h·K)",
            (
                "h_c = 2.71·1.15·(1/(39.37·d_m))^0.2·(0.55/T_av)^0.181·|t_s − t_a|^0.266·1.8^1.266·√(196.85·V/68.9 + "
                "1) kcal/(m²·h·K)"
            ),
            "T_av = (t_s + t_a)/2 + 273.15, d_m = d_n, at most 0.6 m and 0.6 m for flat walls",
            "1 kcal/(m²·h·K) = 1.163 W/(m²·K)",
        ),
        assumptions=(
            "Each layer keeps the conductivity given for its mean temperature.",
            "The hot face of the insulation has the temperature of the medium or wall.",
        ),
        limitations=(
            (
                "The standard was read with its amendment 1; the second amendment that the Bureau of Indian Standards "
                "lists could not be read."
            ),
            (
                "The conductivity changes with temperature: take it at the mean of the two faces of each layer and "
                "repeat."
            ),
            "Fittings, valves and flanges are not included: see mechanical/P-814.",
        ),
        sources=(IS14164,),
        related=(
            "mechanical/P-802",
            "mechanical/H-5102",
            "mechanical/H-4008",
        ),
        formula=_formula,
    )
)
