"""Shared sources and heat balance of the thermal speeds of rolling bearings (M-3205, M-3206)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Source

from ._strength import bisect

NSK_THERMAL = Source(
    title="Engineering Calculator for Frictional Moment, Reference Speed, and Thermal Permissible Speed",
    publisher="NSK (knowledge base, read in December 2026)",
    license_status="cite_only",
    section="Frictional Moment, Reference Speed, Thermal Permissible Speed",
    url="https://www.nsk.com/engineering/knowledge-base/brgcalc-frictional-oment-reference-speed-thermal-permissible-speed",
    note="Friction torque, reference conditions of ISO 15312:2003, heat balance and heat flow density with the exponent −0.34.",
)
PARKER_REFERENCE = Source(
    title="Parker, N.: Ball Bearing Thermal Speed Rating",
    publisher="Power Transmission Engineering, October 2022, pages 42 to 45",
    license_status="cite_only",
    section="page 44",
    url="https://ik.imagekit.io/agmamedia/issues/1022/ball-bearing-thermal-speed-rating.pdf",
    note="ISO 15312:2018 for a 6205 bearing: 13 300 rpm. The page takes the bore as 15 mm in the seat area by mistake; "
    "with 25 mm the same formulas give 14 420 rpm, next to the 14 400 rpm in the maker's catalogue that it quotes.",
)
PARKER_PERMISSIBLE = Source(
    title="Parker, N.: Thermally Safe Operating Speed — DIN 732",
    publisher="Power Transmission Engineering, February 2023, pages 30 to 35",
    license_status="cite_only",
    section="pages 31 to 35",
    url="https://ik.imagekit.io/agmamedia/issues/0223/thermally-safe-operating-speed-din-732.pdf",
    note="Heat flows, lubricant and load parameter, the closed formula for the speed ratio and f_1 of deep groove ball "
    "bearings. The page prints the external heat with a plus sign; here heat from outside lowers the speed. Its sample "
    "value 1.26 for the speed ratio is an arithmetic slip: the printed formula gives 0.90.",
)
AXOMEK = Source(
    title="Bearing friction and thermal speeds",
    publisher="Axomek (guide, read in December 2026)",
    license_status="cite_only",
    section="Thermal speeds; example with a 6207 bearing",
    url="https://axomek.com/guides/theory/bearing-friction/",
    note="K_L·f_n^(5/3) + K_P·f_n = 1 and a full example after DIN 732 and ISO 15312.",
)
REFERENCE_VISCOSITY = 12.0  # mm²/s at 70 °C, radial bearings
REFERENCE_RISE = 50.0  # K, from 20 °C to 70 °C
LARGEST_BORE = 1000.0  # mm


def seat_area(calc_id: str, v) -> float:
    """Area of both seats in mm² with a check of the sizes."""
    bore, outside = v["bore"], v["outside_diameter"]
    if outside <= bore:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the outside diameter ({outside:g} mm) is not larger than the bore ({bore:g} mm).",
            hint="Give the bore d and the outside diameter D of the bearing.",
        )
    if bore > LARGEST_BORE:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the bore is {bore:g} mm. The method ends at 1000 mm.",
            hint="Ask the maker of the bearing for the thermal speeds.",
        )
    return v["seat_area"] if v["seat_area"] is not None else math.pi * v["width"] * (outside + bore)


def heat_flow_density(area: float) -> float:
    """Reference heat flow density of radial bearings in W/mm², for 50 K."""
    return 0.016 if area <= 50000.0 else 0.016 * (area / 50000.0) ** -0.34


def load_factor(calc_id: str, v, load: float) -> float:
    """f_1 as given, or by the formula for deep groove ball bearings."""
    if v["load_factor"] is not None:
        return v["load_factor"]
    if v["static_load_rating"] is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: load_factor or static_load_rating is needed.",
            hint="Give f_1 from the catalogue. For a deep groove ball bearing the static load rating is enough.",
        )
    return 0.0009 * math.sqrt(load / (v["static_load_rating"] * 1e3))


def torques(
    speed: float, viscosity: float, mean: float, base: float, factor: float, load: float
) -> tuple[float, float]:
    """Friction torque without load and from the load in N·mm."""
    return 1e-7 * base * (viscosity * speed) ** (2.0 / 3.0) * mean**3, factor * load * mean


def balance_speed(heat: float, viscosity: float, mean: float, base: float, factor: float, load: float) -> float:
    """Speed in rpm at which the friction power equals the heat flow in W."""

    def surplus(speed: float) -> float:
        return math.pi * speed / 30000.0 * sum(torques(speed, viscosity, mean, base, factor, load)) - heat

    high = 1.0
    while surplus(high) < 0.0:
        high *= 4.0
    return bisect(surplus, 0.0, high)
