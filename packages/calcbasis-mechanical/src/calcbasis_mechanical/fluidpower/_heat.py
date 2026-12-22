"""Shared inputs and sources of the heat balance of hydraulic systems.

Units inside the formulas: power kW, volume L, temperature °C, area m², heat transfer coefficient W/(m²·K).
"""

from __future__ import annotations

from calcbasis import Source

from ._oil import positive

ESPOSITO_COOLER = Source(
    title="Worked examples of chapter 11, Ancillary hydraulic devices, of A. Esposito, Fluid Power with Applications",
    publisher="FOSSEE, IIT Bombay (Python companion of the textbook)",
    license_status="method_cited",
    url="https://tbc-python.fossee.in/convert-notebook/Fluid_Power_With_Applications_by_A._Esposito/"
    "Chapter_11_Ancillary_Hydraulic_Devices.ipynb",
    note="Examples 11.4 and 11.5 (rating of a heat exchanger) were read in the companion notebook; the book itself "
    "was not read.",
)
HAWE_TANK = Source(
    title="Fluid lexicon: heat dissipation, reservoir",
    publisher="HAWE Hydraulik",
    license_status="method_cited",
    url="https://www.hawe.com/fluid-lexicon/detail/heat-dissipation-reservoir/",
    note="Read for the heat transfer coefficient of a tank: about 11 to 15 W/(m²·K) in still air and about 20 in "
    "moving air. The formula on the page is a picture that could not be read.",
)
HAWE_BALANCE = Source(
    title="Fluid lexicon: heat balance in hydraulic systems",
    publisher="HAWE Hydraulik",
    license_status="method_cited",
    url="https://www.hawe.com/fluid-lexicon/detail/heat-balance-in-hydraulic-systems/",
    note="Read for the heat balance with the heat capacity of the oil and for the lower range of the heat transfer "
    "coefficient, 5.8 to 11.6 W/(m²·K) depending on the ventilation.",
)
HAWE_OIL = Source(
    title="Fluid lexicon: oil heating",
    publisher="HAWE Hydraulik",
    license_status="method_cited",
    url="https://www.hawe.com/fluid-lexicon/detail/oil-heating/",
    note="Read for the specific heat of oil, about 1.88 kJ/(kg·K).",
)

HEAT_DENSITY = positive(
    "density",
    "Density of the oil.",
    "kg/m**3",
    "ρ",
    required=False,
    default=895.0,
    default_reason="mineral oil of the worked example of Esposito",
)
HEAT_CAPACITY = positive(
    "specific_heat",
    "Specific heat capacity of the oil.",
    "J/(kg*K)",
    "c",
    required=False,
    default=1880.0,
    default_reason="oil, HAWE fluid lexicon",
    soft_min=1000.0,
    soft_max=4500.0,
    range_reason="oils lie near 1800 to 2100 J/(kg·K) and water at 4180; check the unit",
)
