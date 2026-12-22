"""Shared sources, inputs and arithmetic of the contact and film thickness calculations (M-14xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

HERTZ = Source(
    title="Hertz theory of elastic contact (theory of elasticity)",
    license_status="public_domain",
    note="Two smooth elastic half-spaces with a parabolic gap touch over an ellipse with an ellipsoidal pressure "
    "distribution. Written with E' and R as in NASA RP-1105, section 7; the elliptic integrals are evaluated "
    "exactly, not with the curve fits of that report.",
)


def rp1105(section: str, note: str = "") -> Source:
    return Source(
        title="Hamrock, B. J.; Anderson, W. J.: Rolling-Element Bearings (NASA RP-1105)",
        publisher="NASA, 1983",
        license_status="public_domain",
        section=section,
        url="https://ntrs.nasa.gov/api/citations/19830018943/downloads/19830018943.pdf",
        note=note,
    )


FULLY_FLOODED = Source(
    title="Hamrock, B. J.; Dowson, D.: Theoretical Results for Fully Flooded, Elliptical Hydrodynamic Contacts "
    "(NASA TM-81696)",
    publisher="NASA, 1982",
    license_status="public_domain",
    section="equations 8.23, 8.26, 8.27, 8.41 and 8.42",
    url="https://ntrs.nasa.gov/api/citations/19830005187/downloads/19830005187.pdf",
    note="Equation 8.23 gives the smallest and 8.41 the central film of an elliptical contact, 8.26 (Dowson 1968) and "
    "8.42 (Dowson and Toyoda 1979) those of a line contact.",
)
APPLICATIONS = Source(
    title="Hamrock, B. J.; Dowson, D.: Applications of Film Thickness Equations (NASA TM-81701)",
    publisher="NASA, 1983",
    license_status="public_domain",
    section="sections 13.1 to 13.3",
    url="https://ntrs.nasa.gov/api/citations/19830021442/downloads/19830021442.pdf",
    note="Worked examples of a ball on a plane and in a groove, rolling bearings and involute gears; used as "
    "verification cases.",
)


def positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(
        name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


def _modulus(body: int) -> Param:
    return Param(
        f"modulus_{body}",
        f"Modulus of elasticity of body {body}.",
        unit="MPa",
        symbol=f"E_{body}",
        default=206000.0,
        default_reason="steel",
        hard_min=0.0,
        hard_min_exclusive=True,
    )


def _poisson(body: int) -> Param:
    return Param(
        f"poisson_ratio_{body}",
        f"Poisson's ratio of body {body}.",
        symbol=f"ν_{body}",
        default=0.3,
        default_reason="steel",
        hard_min=0.0,
        hard_max=0.5,
        range_reason="Poisson's ratio of solids lies between 0 and 0.5",
    )


MATERIAL = (_modulus(1), _poisson(1), _modulus(2), _poisson(2))
ALLOWABLE_PRESSURE = positive(
    "allowable_pressure",
    "Allowable contact pressure of the weaker body (optional); gives the load the contact may carry.",
    "MPa",
    "p_lim",
    required=False,
)


def radius(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text + " Negative for a hollow surface; leave it out for a flat one.",
        unit="mm",
        symbol=symbol,
        required=False,
    )


LUBRICANT = (
    positive(
        "mean_speed",
        "Mean speed of the two surfaces through the contact, (u_1 + u_2)/2, both measured from the contact point. "
        "In pure rolling this is the rolling speed.",
        "m/s",
        "u",
    ),
    positive(
        "dynamic_viscosity",
        "Dynamic viscosity of the oil at the temperature of the surfaces before the contact and at atmospheric "
        "pressure.",
        "mPa*s",
        "η_0",
    ),
    positive(
        "pressure_viscosity_coefficient",
        "Pressure-viscosity coefficient of the oil, η = η_0·exp(α·p). The NASA examples use 20 to 23 per GPa for "
        "mineral oil.",
        "1/GPa",
        "α",
    ),
)


def effective_modulus(v) -> float:
    """E' = 2/[(1 − ν_1²)/E_1 + (1 − ν_2²)/E_2] in MPa."""
    return 2.0 / sum((1.0 - v[f"poisson_ratio_{i}"] ** 2) / v[f"modulus_{i}"] for i in (1, 2))


def curvature(calc_id: str, v, name: str) -> float:
    """Curvature 1/r in 1/mm; a radius that is not given means a flat surface."""
    value = v[name]
    if value is None:
        return 0.0
    if value == 0.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: {name} is zero.",
            hint="Leave the radius out for a flat surface, or give a negative radius for a hollow one.",
        )
    return 1.0 / value


def elliptic(complement: float) -> tuple[float, float]:
    """K(m) and S = 1 − E(m)/K(m) for m = 1 − complement, by the arithmetic-geometric mean."""
    a, g, power = 1.0, math.sqrt(complement), 0.5
    total = power * (1.0 - complement)
    while abs(a - g) > 1e-16 * a and power < 1e6:
        c = 0.5 * (a - g)
        a, g = 0.5 * (a + g), math.sqrt(a * g)
        power *= 2.0
        total += power * c * c
    return 0.5 * math.pi / a, total


def curvature_ratio(k: float) -> float:
    """Ratio of the relative curvatures 1/R_b : 1/R_a that belongs to a contact ellipse with a/b = k ≥ 1."""
    complement = 1.0 / (k * k)
    s = elliptic(complement)[1]
    return (1.0 - complement - s) / (complement * s)


def ellipse_ratio(ratio: float) -> float:
    """a/b of the contact ellipse for a ratio of the relative curvatures ≥ 1."""
    if ratio <= 1.0 + 1e-10:
        return 1.0
    low, high = 1.0 + 1e-11, ratio + 1.0
    for _step in range(200):
        middle = math.sqrt(low * high)
        if curvature_ratio(middle) < ratio:
            low = middle
        else:
            high = middle
        if high - low <= 1e-14 * high:
            break
    return 0.5 * (low + high)


def hertz_ellipse(load: float, modulus: float, small: float, large: float) -> tuple[float, float, float, float]:
    """a, b, p_max and the approach (N, MPa, mm) for the relative curvatures ``small`` ≤ ``large`` in 1/mm."""
    k = ellipse_ratio(large / small)
    first, s = elliptic(1.0 / (k * k))
    second = first * (1.0 - s)
    r = 1.0 / (small + large)
    a = (6.0 * k * k * second * load * r / (math.pi * modulus)) ** (1.0 / 3.0)
    b = a / k
    approach = first * (9.0 / (2.0 * second * r) * (load / (math.pi * k * modulus)) ** 2) ** (1.0 / 3.0)
    return a, b, 1.5 * load / (math.pi * a * b), approach
