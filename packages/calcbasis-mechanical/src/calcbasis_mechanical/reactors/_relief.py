"""Shared parts of the emergency relief of reactors: sources, inputs and the flow per area of a flashing mixture.

Relations in SI units: Pa, kg, m³, J, K. The quotient h/Δv is the heat of evaporation over the change of the specific
volume, which the equation of Clapeyron ties to the slope of the vapour pressure: h/Δv = T·dp/dT.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._common import ZERO, missing, positive

RELIEF_REVIEW = Source(
    title="The design of reactor relief systems, IChemE Symposium Series No. 115, pages 125 to 139",
    publisher="H. A. Duxbury and A. J. Wilday, Institution of Chemical Engineers",
    license_status="method_cited",
    section="Equations 1 to 5, examples 1 and 2",
    url="https://www.icheme.org/media/12157/x-paper-10.pdf",
    note="Read as page images for the methods of Leung and of Fauske, the equilibrium rate model, the relief of gassy "
    "reactions and the numbers of both examples, which are used as verification cases.",
)
HEATED_VESSEL = Source(
    title="The use of DIERS methods for two-phase relief of vaporisers, IChemE Symposium Series No. 102, pages 187 to "
    "199",
    publisher="A. J. Wilday, Institution of Chemical Engineers",
    license_status="method_cited",
    section="Methods 1 to 3 and appendix",
    url="https://www.icheme.org/media/25214/hazards-from-pressure-icheme-symposium-series-102-1987-15-wilday.pdf",
    note="Read as page images. The three relations were derived again from the balances of heat and mass.",
)
VOLUME = positive("volume", "Inner volume of the vessel.", "m**3", "V")
MASS = positive("mass", "Mass of the content when relief starts.", "kg", "m_0")
SPECIFIC_HEAT = positive("specific_heat", "Specific heat capacity of the liquid.", "kJ/(kg*K)", "c_L")
EVAPORATION = (
    positive(
        "evaporation_heat",
        "Heat of evaporation, mean over the relief. Give it with volume_change, or give pressure_slope.",
        "kJ/kg",
        "h_v",
        required=False,
    ),
    positive(
        "volume_change",
        "Specific volume of the vapour less that of the liquid, mean over the relief.",
        "m**3/kg",
        "Δ v",
        required=False,
    ),
    positive(
        "pressure_slope",
        "Rise of the vapour pressure per kelvin, mean over the relief; replaces heat of evaporation and volume change.",
        "kPa/K",
        "p_T",
        required=False,
    ),
)
MASS_FLUX = positive(
    "mass_flux",
    "Mass flow per area that the vent passes with the two-phase mixture. Without it the equilibrium rate model is used.",
    "kg/(m**2*s)",
    "G",
    required=False,
)
FLOW_FACTOR = Param(
    "flow_factor",
    "Reduction of the flow by friction in the vent line, for the equilibrium rate model: 0.65 for a line of 200 "
    "diameters.",
    unit="1",
    symbol="F",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
    required=False,
    default=1.0,
    default_reason="short vent without friction",
)


def quotient(calc_id: str, v, kelvin: float) -> float:
    """h/Δv in Pa from either way to give it."""
    heat, change, slope = v["evaporation_heat"], v["volume_change"], v["pressure_slope"]
    if slope is not None:
        if heat is not None or change is not None:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: give pressure_slope, or evaporation_heat with volume_change, not both.",
                hint="Remove one of them.",
            )
        return 1000.0 * slope * kelvin
    if heat is None or change is None:
        raise missing(
            calc_id,
            "the data of evaporation are missing.",
            "Give evaporation_heat and volume_change, or pressure_slope.",
        )
    return 1000.0 * heat / change


def flashing_flux(v, ratio: float, kelvin: float) -> float:
    """Mass flow per area: as given, or by the equilibrium rate model with the factor for friction."""
    if v["mass_flux"] is not None:
        return v["mass_flux"]
    return v["flow_factor"] * ratio / math.sqrt(1000.0 * v["specific_heat"] * kelvin)


def circle(area: float) -> float:
    return math.sqrt(4.0 * area / math.pi)


def absolute(t: float) -> float:
    return t + ZERO
