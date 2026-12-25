"""mechanical/H-8203 — electric heating element in a furnace."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._radiation import AHTT_ENCLOSURE, emissive_power, emissivity, temperature_of

CALC_ID = "mechanical/H-8203"


ELEMENT = own(
    "Resistance element that radiates",
    "Derived from Ohm's law, the resistance of a prismatic conductor and the exchange of radiation with the furnace.",
)


def _formula(v, ctx):
    needs = ("wire_diameter",) if v["section"] == "wire" else ("strip_width", "strip_thickness")
    if any(v[n] is None for n in needs):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a {v['section']} needs {' and '.join(needs)}.", hint="Give its size in mm."
        )
    if v["section"] == "wire":
        size = v["wire_diameter"] / 1000.0
        area, around = math.pi * size * size / 4.0, math.pi * size
    else:
        size, width = v["strip_thickness"] / 1000.0, v["strip_width"] / 1000.0
        if size > width:
            raise scope_error(CALC_ID, "the strip is thicker than wide.", "Exchange the two sizes.")
        area, around = size * width, 2.0 * (size + width)
    power, voltage = v["power"] * 1000.0, v["voltage"]
    resistance = voltage**2 / power
    length = resistance * area / v["resistivity"]
    load = power / (length * around)
    furnace = emissive_power(v["furnace_temperature"])
    element = temperature_of(furnace + load / v["exchange_factor"])
    if element > 3000.0:
        raise scope_error(CALC_ID, "the element would pass 3000 °C.", "Take a thicker one.")
    out = {
        "resistance": resistance,
        "current": power / voltage,
        "length": length,
        "surface_load": load / 1e4,
        "element_temperature": element,
        "current_density": power / voltage / (area * 1e6),
        "surface_area": length * around * 1e4,
    }
    if v["load_limit"] is not None:
        ratio = (load / 1e4 / v["load_limit"]) ** (1.0 / 3.0)
        out |= {"smallest_size": size * ratio * 1000.0, "length_at_limit": length * ratio**2}
        if ratio > 1.0 + 1e-9:
            ctx.warn("load_too_high", "The surface load passes its limit: take a thicker element.")
    if v["element_limit"] is not None:
        if v["element_limit"] <= v["furnace_temperature"]:
            raise scope_error(CALC_ID, "element_limit is not above the furnace.", "Take another alloy.")
        out["load_at_limit_temperature"] = v["exchange_factor"] * (emissive_power(v["element_limit"]) - furnace) / 1e4
        if element > v["element_limit"]:
            ctx.warn("element_too_hot", "The element passes the limit of its alloy.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electric furnace heating element: length, surface load and temperature",
        version="1.0.0",
        summary=(
            "Resistance, length and surface load of a wire or strip element for a power and voltage, the "
            "temperature it reaches by radiation in the furnace, and the size that keeps the surface load at a "
            "limit."
        ),
        keywords=(
            "heating element surface load",
            "resistance wire furnace design",
            "element temperature furnace",
            "watt density heating wire",
            "electric furnace element length",
            "电热元件表面负荷",
            "电阻丝计算",
            "电炉丝长度",
            "电热丝温度",
            "电阻炉设计",
            "电阻带尺寸",
        ),
        inputs=(
            positive("power", "Power of one element.", "kW", "P"),
            positive("voltage", "Voltage across the element.", "V", "U"),
            positive("resistivity", "Resistivity at the temperature of the element.", "ohm*m", "ρ_e"),
            Param("section", "Round wire or flat strip.", kind="choice", choices=("wire", "strip")),
            positive("wire_diameter", "Diameter of the wire.", "mm", "d", required=False),
            positive("strip_width", "Width of the strip.", "mm", "b", required=False),
            positive("strip_thickness", "Thickness of the strip.", "mm", "a", required=False),
            temperature("furnace_temperature", "Temperature of the furnace.", "t_f"),
            emissivity(
                "exchange_factor",
                "Share of black body radiation that the element gives to the furnace, with its emissivity and the shading by coils and grooves.",
                "ε",
            ),
            positive("load_limit", "Highest permitted surface load.", "W/cm**2", "p_m", required=False),
            temperature("element_limit", "Highest temperature the alloy may see.", "t_m", required=False),
        ),
        outputs=(
            Output("resistance", "Resistance of the hot element.", "ohm", "R"),
            Output("current", "Current.", "A", "I"),
            Output("length", "Length of wire or strip.", "m", "L"),
            Output("surface_load", "Surface load.", "W/cm**2", "p"),
            Output("element_temperature", "Temperature of the element.", "degC", "t_e"),
            Output("current_density", "Current per area of section.", "A/mm**2", "j"),
            Output("surface_area", "Surface of the element.", "cm**2", "A"),
            Output(
                "smallest_size",
                (
                    "Diameter, or thickness at the same ratio of width to thickness, that keeps the surface load at its "
                    "limit."
                ),
                "mm",
                "d_m",
            ),
            Output("length_at_limit", "Length with that size.", "m", "L_m"),
            Output(
                "load_at_limit_temperature",
                "Surface load that brings the element to its highest temperature.",
                "W/cm**2",
                "p_t",
            ),
        ),
        formulas=(
            "R = U²/P, I = P/U, L = R·S/ρ_e, S = π·d²/4 or a·b",
            "A = L·C, C = π·d or 2·(a + b), p = P/A, j = I/S",
            "ε·σ·(T_e⁴ − T_f⁴) = p",
            "p ~ 1/size³: d_m = d·(p/p_m)^(1/3), L_m = L·(d_m/d)²",
            "p_t = ε·σ·(T_m⁴ − T_f⁴)",
        ),
        assumptions=(
            ("The element gives off all its heat by radiation, and its temperature is even over section and length."),
            "The resistivity is that of the hot element.",
        ),
        limitations=(
            "Convection helps at low temperature: the element is then colder than found here.",
            (
                "Elements in grooves and tubes, close coils and nearby charges change the exchange factor along the "
                "element: keep a distance to element_limit."
            ),
            "The permitted surface load falls with the furnace temperature: take it from the maker of the alloy.",
        ),
        sources=(
            ELEMENT,
            AHTT_ENCLOSURE,
        ),
        related=(
            "mechanical/V-9608",
            "mechanical/F-7208",
            "mechanical/H-1104",
            "mechanical/H-4008",
        ),
        formula=_formula,
    )
)
