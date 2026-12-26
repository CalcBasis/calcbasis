"""Shared inputs, sources and relations of the insulation of equipment and of wet surfaces."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._common import _ahtt, coefficient, fraction, own, positive, saturation_pressure, scope_error, temperature

LEWIS = 0.847  # air and water vapour
CP_AIR = 1006.0  # J/(kg·K)
LATENT_ICE = 2.837e6  # J/kg, sublimation

COVER = own(
    "Heat flow through an insulated flat or cylindrical wall",
    "Derived from Fourier's law with the resistance of the insulation and of its surface in series; no empirical "
    "constant is used.",
)
LEWIS_SOURCE = _ahtt(
    "Section 11.7, equations 11.47, 11.48 and 11.73, examples 11.12 and 11.13, problem 11.33",
    "Read for the coefficient of mass transfer from that of heat, for the Lewis number 0.847 of air and water vapour, "
    "the mass fraction at a wet surface, the specific heat 1006 J/(kg·K) of air, the heat of evaporation at 15 °C "
    "(2.466 MJ/kg) and 60 °C (2.359 MJ/kg), between which a straight line is drawn, and that of ice (2.837 MJ/kg).",
)

BODY = Param(
    "body",
    "flat: walls, ducts and vessels much wider than the insulation is thick; cylinder: pipes and slender vessels.",
    kind="choice",
    choices=("flat", "cylinder"),
)
DIAMETER = positive("diameter", "Diameter under the insulation, for a cylinder.", "mm", "D", required=False)
THICKNESS = positive("insulation_thickness", "Thickness of the insulation.", "mm", "s")
CONDUCTIVITY = positive(
    "conductivity", "Thermal conductivity of the insulation at its mean temperature.", "W/(m*K)", "k"
)
SURFACE = coefficient("coefficient", "Surface coefficient of convection and radiation outside the insulation.", "h")
AMBIENT = temperature("ambient_temperature", "Temperature of the air around it.", "t_a")
HUMIDITY = fraction("relative_humidity", "Relative humidity of the air.", "φ")


def base_diameter(calc_id: str, v) -> float | None:
    """Diameter in mm, or None for a flat wall."""
    if v["body"] == "flat":
        return None
    if v["diameter"] is None:
        raise CalcError("missing_input", f"{calc_id}: a cylinder needs diameter.", hint="Give the bare diameter.")
    return v["diameter"]


def cover(diameter: float | None, thickness: float, conductivity: float) -> tuple[float, float]:
    """Resistance of a layer in m²·K/W and its outer area, both per area of the bare surface; lengths in mm."""
    if diameter is None:
        return thickness / 1000.0 / conductivity, 1.0
    ratio = 1.0 + 2.0 * thickness / diameter
    return diameter / 2000.0 * math.log(ratio) / conductivity, ratio


def thickness_for(diameter: float | None, resistance_length: float) -> float:
    """Thickness in mm at which (D_o/2)·ln(D_o/D), or s when flat, reaches a length in mm."""
    if diameter is None:
        return resistance_length
    low, high = 0.0, resistance_length
    for _ in range(100):
        middle = (low + high) / 2.0
        reached = (diameter / 2.0 + middle) * math.log1p(2.0 * middle / diameter)
        low, high = (middle, high) if reached < resistance_length else (low, middle)
    return high


def latent_heat(t: float) -> float:
    """Heat of evaporation of water in J/kg, or of sublimation below 0 °C."""
    return LATENT_ICE if t < 0.0 else 2.466e6 + (2.359e6 - 2.466e6) / 45.0 * (t - 15.0)


def vapor_fraction(vapor: float, pressure: float) -> float:
    """Mass fraction of water vapour from its pressure and that of the moist air, in Pa."""
    x = vapor / pressure
    return 18.02 * x / (18.02 * x + 28.96 * (1.0 - x))


def vapor_exchange(calc_id: str, v, surface: float) -> dict[str, float]:
    """Mass flux of vapour from a wet surface in kg/(m²·s), negative when it condenses, with its heat flux."""
    pressure = v["pressure"] * 1000.0
    outside = v["relative_humidity"] * saturation_pressure(calc_id, v["ambient_temperature"])
    at_surface = saturation_pressure(calc_id, surface)
    if max(outside, at_surface) > 0.3 * pressure:
        raise scope_error(
            calc_id, "vapour makes up more than 30 % of the air.", "The relation holds for low rates of mass transfer."
        )
    transfer = v["convection_coefficient"] / (CP_AIR * LEWIS ** (2.0 / 3.0))
    flux = transfer * (vapor_fraction(at_surface, pressure) - vapor_fraction(outside, pressure))
    return {"flux": flux, "heat": flux * latent_heat(surface), "outside": outside, "surface": at_surface}


PRESSURE = Param(
    "pressure",
    "Pressure of the air.",
    unit="kPa",
    symbol="p",
    hard_min=20.0,
    hard_max=500.0,
    default=101.325,
    default_reason="air at sea level",
)
CONVECTION = coefficient("convection_coefficient", "Surface coefficient of convection alone, without radiation.", "h_c")


def inward_vapor(vapor: float, t_surface: float, t_cold: float, barrier: float, layer: float, calc_id: str):
    """Vapour flux into cold insulation and where it begins to condense.

    The vapour pressure falls in a straight line over the resistance and may nowhere pass saturation, so the flux is
    the largest (p − p_sat(z))/(R_barrier + z·R_layer) over the depth z; behind that depth the insulation is wet.
    """

    def flux(z):
        t = t_surface + z * (t_cold - t_surface)
        return (vapor - saturation_pressure(calc_id, t)) / (barrier + z * layer)

    count = 400
    best = max(range(1, count + 1), key=lambda i: flux(i / count))
    low, high = max(best - 1, 1e-3) / count, min(best + 1, count) / count
    for _ in range(100):
        a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
        low, high = (a, high) if flux(a) < flux(b) else (low, b)
    z = 1.0 if best == count and flux(1.0) >= flux(high) else (low + high) / 2.0
    return flux(z), z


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


def is14164_coefficients(
    surface: float, air: float, emissivity: float, speed: float, diameter: float
) -> tuple[float, float]:
    """Coefficients of convection and radiation of IS 14164 annex B in W/(m²·K); °C, m/s and m."""
    apart = surface - air
    radiation = 4.876e-8 * emissivity * ((surface + 273.0) ** 4 - (air + 273.0) ** 4) / apart
    mean = (surface + air) / 2.0 + 273.15
    convection = 2.71 * 1.15 * (1.0 / (39.37 * diameter)) ** 0.2 * (0.55 / mean) ** 0.181
    convection *= abs(apart) ** 0.266 * 1.8**1.266 * math.sqrt(196.85 * speed / 68.9 + 1.0)
    return KCAL * convection, KCAL * radiation
