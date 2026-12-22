"""Shared constants, inputs and sources of the compressed air calculations.

Units inside the formulas: pressure bar (gauge, made absolute with the atmospheric pressure), temperature °C,
flow m³/min or L/min of free air.
"""

from __future__ import annotations

import math

from calcbasis import Param, Source

KELVIN = 273.15
GAS_CONSTANT = 8.314462618
"""Molar gas constant, J/(mol·K)."""
M_AIR = 0.028965
"""Molar mass of dry air, kg/mol."""
M_WATER = 0.018016
"""Molar mass of water, kg/mol."""

NPL_HUMIDITY = Source(
    title="How do I convert between units of dew point and relative humidity?",
    publisher="National Physical Laboratory (UK)",
    license_status="method_cited",
    section="Equations 2 and 3 (Magnus formulas over water and over ice)",
    url="https://npl.co.uk/resources/q-a/how-do-i-convert-between-units-of-dew-point-and-re",
    note="Read for the coefficients 17.62 and 243.12 °C over water (within 0.6 % from -45 to 60 °C) and 22.46 and "
    "272.62 °C over ice (within 1 % from -65 to 0 °C), and the pressure 611.2 Pa.",
)
ATLAS_COPCO = Source(
    title="Compressed Air Manual, 9th edition",
    publisher="Atlas Copco",
    license_status="method_cited",
    section="1.4.2 Moist air; compressed air dryers",
    url="https://atlascopco.com/content/dam/atlas-copco/local-countries/australia/documents/"
    "Compressed-Air-Manual-9th-edition_compressed.pdf",
    note="Read for two printed examples: 200 L/s of air at 20 °C and 80 % relative humidity carry about 10 L of water "
    "per hour, and a pressure dew point of +2 °C at 7 bar equals about -23 °C at atmospheric pressure.",
)
ESPOSITO_AIR = Source(
    title="Worked examples of chapter 13, Pneumatics: air preparation and components, of A. Esposito, Fluid Power with "
    "Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_13_Pneumatics_Air_Preparation_and_components.ipynb",
    note="Examples 13.7 (receiver) and 13.9 (moisture) were read in the companion notebook; the book itself was not "
    "read.",
)


def gauge(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name,
        description + " Gauge pressure.",
        unit="bar",
        symbol=symbol,
        hard_min=0.0,
        soft_max=16.0,
        range_reason="most compressed air networks work below about 10 bar; check the unit",
        **kwargs,
    )


def vapour_pressure_water(temperature: float) -> float:
    """Saturation pressure over water in bar, temperature in °C."""
    return 611.2e-5 * math.exp(17.62 * temperature / (243.12 + temperature))


def dew_point_water(vapour_bar: float) -> float:
    x = math.log(vapour_bar / 611.2e-5)
    return 243.12 * x / (17.62 - x)


def frost_point_ice(vapour_bar: float) -> float:
    x = math.log(vapour_bar / 611.2e-5)
    return 272.62 * x / (22.46 - x)
