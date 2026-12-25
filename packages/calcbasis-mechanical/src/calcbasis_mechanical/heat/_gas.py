"""Emissivity of water vapour and carbon dioxide by the weighted sum of grey gases, and the mean beam length."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._common import _ahtt, own, positive, scope_error

ATM = 101.325  # kPa
WSGG = Source(
    title="New Weighted Sum of Gray Gases (WSGG) Models for Radiation Calculation in Carbon Capture Simulations: "
    "Evaluation and Different Implementation Techniques",
    publisher="O. A. Marzouk and E. D. Huckaby, 7th U.S. National Combustion Meeting, Atlanta",
    year=2011,
    license_status="method_cited",
    section="Appendices A and B, table 7",
    url="https://arxiv.org/abs/2411.18467",
    note="Read for the coefficients of the model of Smith, Shen and Friedman (1982) for air firing, three grey gases "
    "and one clear gas, and for the straight interpolation between the ratios of water vapour to carbon dioxide.",
)
AHTT_GAS = _ahtt(
    "Section 10.5, equations 10.57 and 10.58, table 10.4, example 10.11",
    "Read for the mean beam length, its reduction by 10 %, the absorptivity of a gas for the radiation of a colder "
    "wall and the combustor of the example.",
)
GAS_EXCHANGE = own(
    "Exchange between a grey gas and a grey wall",
    "Derived from the balance of emitted, reflected and absorbed radiation of an even wall around an even gas.",
)

# Per ratio p_w/(p_w + p_c): absorption coefficients in 1/(atm·m) and the polynomial of each weight in T (K).
_MODEL = {
    "carbon_dioxide": (
        (0.3966, (0.4334e-1, 2.620e-4, -1.560e-7, 2.565e-11)),
        (15.64, (-0.4814e-1, 2.822e-4, -1.794e-7, 3.274e-11)),
        (394.3, (0.5492e-1, 0.1087e-4, -0.3500e-7, 0.9123e-11)),
    ),
    "half": (
        (0.4303, (5.150e-1, -2.303e-4, 0.9779e-7, -1.494e-11)),
        (7.055, (0.7749e-1, 3.399e-4, -2.297e-7, 3.770e-11)),
        (178.1, (1.907e-1, -1.824e-4, 0.5608e-7, -0.5122e-11)),
    ),
    "two_thirds": (
        (0.4201, (6.508e-1, -5.551e-4, 3.029e-7, -5.353e-11)),
        (6.516, (-0.2504e-1, 6.112e-4, -3.882e-7, 6.528e-11)),
        (131.9, (2.718e-1, -3.118e-4, 1.221e-7, -1.612e-11)),
    ),
    "thin_vapour": (
        (0.4098, (5.977e-1, -5.119e-4, 3.042e-7, -5.564e-11)),
        (6.325, (0.5677e-1, 3.333e-4, -1.967e-7, 2.718e-11)),
        (120.5, (1.800e-1, -2.334e-4, 1.008e-7, -1.454e-11)),
    ),
    "dense_vapour": (
        (0.4496, (6.324e-1, -8.358e-4, 6.135e-7, -13.03e-11)),
        (7.113, (-0.2016e-1, 7.145e-4, -5.212e-7, 9.868e-11)),
        (119.7, (3.500e-1, -5.040e-4, 2.425e-7, -3.888e-11)),
    ),
}
T_MODEL = (600.0, 2400.0)  # K
PATH_MODEL = (0.001, 10.0)  # atm·m

VAPOUR = Param(
    "vapour_pressure",
    "Partial pressure of the water vapour: its volume share times the total pressure.",
    unit="kPa",
    symbol="p_w",
    hard_min=0.0,
)
DIOXIDE = Param("dioxide_pressure", "Partial pressure of the carbon dioxide.", unit="kPa", symbol="p_c", hard_min=0.0)
BEAM = positive("beam_length", "Mean beam length of the gas body, see mechanical/H-4201.", "m", "L")


def grey_gases(vapour: float, dioxide: float, temp: float) -> list[tuple[float, float]]:
    """Weight and absorption coefficient in 1/(atm·m) of the grey gases; partial pressures in kPa, temp in K."""
    ratio = vapour / (vapour + dioxide)
    end = "thin_vapour" if vapour <= 0.5 * ATM else "dense_vapour"
    if ratio <= 0.5:
        first, second, share = "carbon_dioxide", "half", 2.0 * ratio
    elif ratio <= 2.0 / 3.0:
        first, second, share = "half", "two_thirds", 6.0 * (ratio - 0.5)
    else:
        first, second, share = "two_thirds", end, 3.0 * (ratio - 2.0 / 3.0)
    gases = []
    for (k1, b1), (k2, b2) in zip(_MODEL[first], _MODEL[second], strict=True):
        weight = sum((x + share * (y - x)) * temp**j for j, (x, y) in enumerate(zip(b1, b2, strict=True)))
        gases.append((weight, k1 + share * (k2 - k1)))
    return gases


def emissivity_of_gas(vapour: float, dioxide: float, path: float, temp: float) -> float:
    """Total emissivity; path is (p_w + p_c)·L in atm·m."""
    return sum(a * -math.expm1(-k * path) for a, k in grey_gases(vapour, dioxide, temp))


def gas_state(calc_id: str, v, ctx, wall: float | None) -> tuple[float, float | None, float]:
    """Emissivity of the gas, its absorptivity for a wall at this temperature in K, and the path in atm·m."""
    vapour, dioxide = v["vapour_pressure"], v["dioxide_pressure"]
    if vapour + dioxide <= 0.0:
        raise scope_error(calc_id, "without water vapour and carbon dioxide the gas does not radiate.", "Give one.")
    path = (vapour + dioxide) / ATM * v["beam_length"]
    if not PATH_MODEL[0] <= path <= PATH_MODEL[1]:
        raise scope_error(
            calc_id,
            f"the product of pressure and beam length, {path:.4g} atm·m, lies outside 0.001 to 10.",
            "The model was fitted between these limits.",
        )
    gas = v["gas_temperature"] + 273.15
    if not T_MODEL[0] <= gas <= T_MODEL[1]:
        raise scope_error(
            calc_id, f"the gas temperature {gas:.4g} K lies outside 600 to 2400 K.", "The model was fitted there."
        )
    absorptivity = None
    if wall is not None:
        cold = max(wall, T_MODEL[0])
        if wall > T_MODEL[1]:
            raise scope_error(calc_id, "the wall is hotter than 2400 K.", "The model was fitted up to there.")
        if wall < T_MODEL[0]:
            ctx.warn(
                "cold_wall",
                "The wall is colder than 600 K, where the model starts; its absorptivity is taken with the emissivity "
                "at 600 K. The share of a cold wall in the balance is small.",
            )
        shorter = max(path * wall / gas, 0.0)
        absorptivity = min(emissivity_of_gas(vapour, dioxide, shorter, cold) * math.sqrt(gas / wall), 1.0)
    return emissivity_of_gas(vapour, dioxide, path, gas), absorptivity, path
