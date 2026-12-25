"""Properties of solids at low temperature and gas conduction in vacuum.

Units inside: SI with temperatures in K. The property fits are those of the cryogenic material database of NIST, a
work of the U.S. government.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from calcbasis import Param, Source

from ._common import own, scope_error
from ._convection import simpson

NIST_SOLIDS = Source(
    title="Cryogenic Material Properties database",
    publisher="National Institute of Standards and Technology (NIST)",
    license_status="public_domain",
    section="Fits of thermal conductivity and specific heat, coefficients a to i of each material page",
    url="https://trc.nist.gov/cryogenics/materials/materialproperties.htm",
    note="Read for the coefficients of the fits, their range and their error against the data (0.5 % to 5 % for the "
    "conductivity).",
)
INTEGRAL = own(
    "Conduction with a conductivity that changes along the way",
    "Derived from Fourier's law: with a constant section the heat flow follows from the integral of the conductivity.",
)
HOLD_UP_TO = 320.0  # K; between the end of a fit near 300 K and this the value at its end is kept

# conductivity in W/(m·K) with its range in K, specific heat in J/(kg·K) with its range
_FITS = {
    "stainless_304": (
        (-1.4087, 1.3982, 0.2543, -0.626, 0.2334, 0.4256, -0.4658, 0.165, -0.0199),
        (4, 300),
        (22.0061, -127.5528, 303.647, -381.0098, 274.0328, -112.9212, 24.7593, -2.239153),
        (4, 300),
    ),
    "stainless_316": (
        (-1.4087, 1.3982, 0.2543, -0.626, 0.2334, 0.4256, -0.4658, 0.165, -0.0199),
        (4, 300),
        (-1879.464, 3643.198, 76.70125, -6176.028, 7437.6247, -4305.7217, 1382.4627, -237.22704, 17.05262),
        (50, 300),
    ),
    "aluminium_6061": (
        (0.07918, 1.0957, -0.07277, 0.08084, 0.02803, -0.09464, 0.04179, -0.00571),
        (4, 300),
        (46.6467, -314.292, 866.662, -1298.3, 1162.27, -637.795, 210.351, -38.3094, 2.96344),
        (4, 300),
    ),
    "aluminium_3003": (
        (0.63736, -1.1437, 7.4624, -12.6905, 11.9165, -6.18721, 1.63939, -0.172667),
        (4, 300),
        (46.6467, -314.292, 866.662, -1298.3, 1162.27, -637.795, 210.351, -38.3094, 2.96344),
        (4, 300),
    ),
    "aluminium_5083": (
        (-0.90933, 5.751, -11.112, 13.612, -9.3977, 3.6873, -0.77295, 0.067336),
        (4, 300),
        (46.6467, -314.292, 866.662, -1298.3, 1162.27, -637.795, 210.351, -38.3094, 2.96344),
        (4, 300),
    ),
    "nickel_steel_9": (
        (-0.0712785, -3.48735, 10.6547, -12.9153, 8.89066, -3.51482, 0.743643, -0.0657884),
        (4, 300),
        (15503.108, -37280.377, 26788.417, 7010.0877, -22731.651, 15386.526, -5175.7968, 896.97274, -64.055866),
        (60, 300),
    ),
    "invar": ((-2.7064, 8.5191, -15.923, 18.276, -11.9116, 4.40318, -0.86018, 0.068508), (4, 300), None, None),
    "inconel_718": ((-8.28921, 39.447, -83.4353, 98.169, -67.2088, 26.7082, -5.7205, 0.51115), (6, 275), None, None),
    "titanium_6al4v": (
        (-5107.8774, 19240.422, -30789.064, 27134.756, -14226.379, 4438.2154, -763.07767, 55.796592),
        (23, 300),
        None,
        None,
    ),
    "g10_normal": (
        (-4.1236, 13.788, -26.068, 26.272, -14.663, 4.4954, -0.6905, 0.0397),
        (10, 300),
        (-2.4083, 7.6006, -8.2982, 7.3301, -4.2386, 1.4294, -0.24396, 0.015236),
        (4, 300),
    ),
    "g10_warp": (
        (-2.64827, 8.80228, -24.8998, 41.1625, -39.8754, 23.1778, -7.95635, 1.48806, -0.11701),
        (12, 300),
        (-2.4083, 7.6006, -8.2982, 7.3301, -4.2386, 1.4294, -0.24396, 0.015236),
        (4, 300),
    ),
    "nylon": (
        (-2.6135, 2.3239, -4.7586, 7.1602, -4.9155, 1.6324, -0.2507, 0.0131),
        (4, 300),
        (-5.2929, 25.301, -54.874, 71.061, -52.236, 21.648, -4.7317, 0.42518),
        (4, 300),
    ),
    "ptfe": (
        (2.738, -30.677, 89.43, -136.99, 124.69, -69.556, 23.32, -4.3135, 0.33829),
        (4, 300),
        (31.88256, -166.51949, 352.01879, -393.44232, 259.98072, -104.61429, 24.99276, -3.20792, 0.16503),
        (4, 300),
    ),
    "copper_rrr100": (
        (2.2154, -0.47461, -0.88068, 0.13871, 0.29505, -0.02043, -0.04831, 0.001281, 0.003207),
        (4, 300),
        (-1.91844, -0.15973, 8.61013, -18.996, 21.9661, -12.7328, 3.54322, -0.3797),
        (4, 300),
    ),
}
MATERIALS = tuple(_FITS)


def kelvin(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="K", symbol=symbol, hard_min=1.0, hard_max=1000.0, **kwargs)


MATERIAL = Param(
    "material",
    "Material; G-10 along the warp or across the layers, copper of high purity with a residual resistance ratio of 100.",
    kind="choice",
    choices=MATERIALS,
)


def _power_fit(c: tuple[float, ...], t: float) -> float:
    x = math.log10(t)
    return 10.0 ** sum(a * x**i for i, a in enumerate(c))


def conductivity(material: str, t: float) -> float:
    c, (_, high), _, _ = _FITS[material]
    t = min(t, high)
    if material != "copper_rrr100":
        return _power_fit(c, t)
    a, b, c2, d, e, f, g, h, i = c
    r = math.sqrt(t)
    return 10.0 ** ((a + c2 * r + e * t + g * t * r + i * t * t) / (1.0 + b * r + d * t + f * t * r + h * t * t))


def specific_heat(material: str, t: float) -> float:
    _, _, c, limits = _FITS[material]
    return _power_fit(c, min(t, limits[1]))


def has_heat(material: str, low: float) -> bool:
    limits = _FITS[material][3]
    return limits is not None and low >= limits[0]


def need_material(calc_id: str, ctx, material: str, cold: float, warm: float) -> None:
    """Refuses temperatures outside the fit; a little above its end the last value is kept, with a warning."""
    low, high = _FITS[material][1]
    if warm <= cold:
        raise scope_error(calc_id, "the warm end is not warmer than the cold end.", "Check the two temperatures.")
    if cold < low or warm > HOLD_UP_TO:
        raise scope_error(
            calc_id,
            f"the data of {material} cover {low} K to {high} K, not {cold:.4g} K to {warm:.4g} K.",
            "Choose temperatures inside the range or another material.",
        )
    if warm > high:
        ctx.warn("above_data", f"Above {high} K, where the data of the material end, the last value is kept.")


def integral(function: Callable[[float], float], low: float, high: float) -> float:
    """Integral over temperature, in the logarithm of it because the fits change fastest at the cold end."""
    return simpson(lambda x: function(math.exp(x)) * math.exp(x), math.log(low), math.log(high), 400)


def conductivity_integral(material: str, low: float, high: float) -> float:
    end = _FITS[material][1][1]
    if low < end < high:
        return conductivity_integral(material, low, end) + (high - end) * conductivity(material, end)
    return integral(lambda t: conductivity(material, t), low, high)


def heat_integral(material: str, low: float, high: float) -> float:
    end = _FITS[material][3][1]
    if low < end < high:
        return heat_integral(material, low, end) + (high - end) * specific_heat(material, end)
    return integral(lambda t: specific_heat(material, t), low, high)
