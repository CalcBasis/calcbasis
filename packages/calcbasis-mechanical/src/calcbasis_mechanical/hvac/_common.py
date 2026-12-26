"""Shared inputs, sources and relations of the heating, ventilation, air conditioning and cooling tower calculations.

The state of humid air comes from the relations of the drying calculations (mechanical/D-1001). Units inside the
formulas: temperatures in °C, pressures in kPa, humidity in kg of water per kg of dry air, enthalpies in kJ per kg
of dry air.
"""

from __future__ import annotations

from calcbasis import CalcError, Param, Source

from ..unitops._common import (  # noqa: F401  (used by the calculations of this package)
    ALTITUDE,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    bisect,
    condensation_temperature,
    enthalpy,
    humidity_at_wet_bulb,
    humidity_from,
    one_of,
    positive,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
    vapor_pressure,
    volume,
    wet_bulb,
)

ZERO = 273.15
STEFAN = 5.670374419e-8  # W/(m²·K⁴)

ISO_7730 = Source(
    title="ISO 7730:2005 Ergonomics of the thermal environment: determination of the PMV and PPD indices",
    publisher="International Organization for Standardization; free sample of the publisher",
    year=2005,
    license_status="method_cited",
    section="Clauses 4 to 6, equations 1 to 12",
    url="https://cdn.standards.iteh.ai/samples/39155/9632a0563ca742209edb45856ff69296/ISO-7730-2005.pdf",
    note="Read for all equations, their constants and their ranges. The annexes are not part of the sample.",
)
ISO_7730_NEW = Source(
    title="ISO/FDIS 7730:2025, final draft of the fourth edition",
    publisher="International Organization for Standardization; free sample of the publisher",
    year=2025,
    license_status="method_cited",
    section="Foreword, main changes",
    url="https://cdn.standards.iteh.ai/samples/85803/e7cc390c64fc4a4db98101ead33019bf/ISO-FDIS-7730.pdf",
    note="Read for the list of changes: parts of the text and the tables of PMV were deleted and the computer program "
    "was corrected. No change of the equations is named. The clauses with the equations are not in the sample.",
)
ISO_7730_OLD = Source(
    title="ISO 7730:1984 Moderate thermal environments: determination of the PMV and PPD indices",
    publisher="International Organization for Standardization; free sample of the publisher",
    year=1984,
    license_status="method_cited",
    section="Clause 3.1 with its note, clause 4 and annex A",
    url="https://cdn.standards.iteh.ai/samples/14566/f8d5f8a0d573403c876a28fd7de956f4/ISO-7730-1984.pdf",
    note="Read for the operative temperature, the air velocity that comes from body movement and the comfort ranges "
    "for sedentary activity, which are used as verification cases.",
)
COMFORT_CODE = Source(
    title="pythermalcomfort 4.9.1, models of thermal comfort",
    publisher="F. Tartarini and S. Schiavon (open source, MIT licence)",
    license_status="open_license",
    section="Source code of the models and of the environment functions",
    url="https://pypi.org/project/pythermalcomfort/4.9.1/",
    note="Read for the constants and the limits of the models that it attributes to the standards. The standards "
    "that are only named there were not read.",
)
NPTEL_COMFORT = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 29: inside and outside design conditions",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Equations 29.7 to 29.11",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2029.pdf",
    note="Read for the globe thermometer, the operative temperature, PMV and PPD and adaptive comfort.",
)
NPTEL_AIR = Source(
    title="NPTEL course 112105129, Refrigeration and Air Conditioning, lecture 30: psychrometry of air conditioning "
    "systems",
    publisher="NPTEL (IIT Kharagpur)",
    license_status="method_cited",
    section="Equations 30.1 to 30.17, questions 4 and 6",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105129/pdf/R&AC%20Lecture%2030.pdf",
    note="Read for the balances of the room and of the coil, the sensible heat factors, the bypass factor and the "
    "worked examples, which are used as verification cases.",
)


def _tower(lecture: int, section: str, note: str) -> Source:
    return Source(
        title=f"NPTEL course 103103035, Mass Transfer Operation 1, module 6, lecture {lecture}: cooling towers",
        publisher="NPTEL (Indian Institutes of Technology)",
        license_status="method_cited",
        section=section,
        url=f"https://archive.nptel.ac.in/content/storage2/courses/103103035/module6/lec{lecture}.pdf",
        note=note,
    )


NPTEL_TOWER = _tower(
    5, "Equations 6.16 to 6.38", "Read for the operating line, the Merkel equation and transfer units."
)
NPTEL_WATER = _tower(
    7,
    "Section 6.7, equations 6.38 to 6.40; example 6.1",
    "Read for the water balance, the rule for evaporation and the example, which is used as a verification case.",
)
NPTEL_EXAMPLES = _tower(8, "Examples 6.2 and 6.3", "Read for the examples, which are used as verification cases.")
EGG_TOWER = Source(
    title="Cooling Tower Design and Optimization, EGG-GTH-5775",
    publisher="EG&G Idaho for the U.S. Department of Energy",
    year=1981,
    license_status="method_cited",
    section="Sections II and III, examples 1 to 3",
    url="https://www.osti.gov/servlets/purl/5281927",
    note="Read for the energy balance, the tower characteristic, how it changes with the ratio of water to air, and "
    "the examples, which are used as verification cases.",
)


def own(title: str, note: str) -> Source:
    return Source(title=title, publisher="CalcBasis", license_status="own_derivation", note=note)


def degrees(name: str, description: str, symbol: str, low: float, high: float, **kwargs) -> Param:
    return Param(name, description, unit="degC", symbol=symbol, hard_min=low, hard_max=high, **kwargs)


def missing(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("missing_input", f"{calc_id}: {text}", hint=hint)


def saturated_enthalpy(t: float, pressure: float) -> float:
    return enthalpy(t, saturated_humidity(t, pressure))


def saturation_from_enthalpy(h: float, pressure: float) -> float:
    """Temperature of saturated air with this enthalpy."""
    return bisect(lambda t: saturated_enthalpy(t, pressure) - h, -50.0, 90.0)


def coil_dew_point(t1: float, w1: float, t2: float, w2: float, pressure: float) -> float | None:
    """Where the line from state 1 through the cooler state 2 meets the saturation curve; None if it misses it."""
    slope = (w1 - w2) / (t1 - t2)

    def gap(t: float) -> float:
        return saturated_humidity(t, pressure) - (w1 - slope * (t1 - t))

    if slope <= 1e-12:
        return condensation_temperature(pressure * w1 / (MOLAR_RATIO + w1))
    low, high = -60.0, t1
    for _ in range(200):  # the gap is convex: find its least value
        a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
        if gap(a) < gap(b):
            high = b
        else:
            low = a
    foot = 0.5 * (low + high)
    if gap(foot) > 0.0:
        return None
    return bisect(gap, foot, t1)
