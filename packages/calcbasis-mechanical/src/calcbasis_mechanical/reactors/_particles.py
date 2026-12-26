"""Shared parts of the catalyst particle calculations: sources, transfer coefficients and the effectiveness factor.

Lengths in m, diffusivities in m²/s inside the relations.
"""

from __future__ import annotations

import math

from calcbasis import Param

from ._common import _fogler, own, positive

DIFFUSION_CHAPTER = _fogler(
    "Chapter 12, diffusion and reaction in porous catalysts, examples 12-1 to 12-4",
    "https://public.websites.umich.edu/~essen/html/byconcept/chapter12.pdf",
    "Read as extracted text for the effective diffusivity, the effectiveness factors, the criteria of Weisz-Prater and "
    "Mears and for the numbers of the examples, which are used as verification cases.",
)
TRANSFER_CHAPTER = _fogler(
    "Chapter 11, external mass transfer, table 11-2 and example 11-3",
    "https://public.websites.umich.edu/~essen/html/byconcept/chapter11.pdf",
    "Read as extracted text for the correlations of the transfer coefficient, their ranges, the scaling of "
    "diffusivities and the conversion under transfer control. The numbers of the example are used as verification "
    "cases.",
)
PARTICLE_BALANCE = own(
    "Diffusion with reaction in a slab, a cylinder and a sphere",
    "Solved in closed form for orders 0 and 1 and by stepping out from the centre for higher orders; no empirical "
    "constant is used.",
)
CURVATURE = {"slab": 0, "cylinder": 1, "sphere": 2, "other": 2}
FAR = 200.0  # beyond this modulus two terms of the series for large values are exact to 1e-4

DIFFUSIVITY = positive("diffusivity", "Effective diffusivity in the particle (see U-6001).", "cm**2/s", "D_e")
SURFACE_CONCENTRATION = positive(
    "surface_concentration", "Concentration at the outer surface of the particle.", "mol/m**3", "C_s"
)


def order(maximum: float = 3.0) -> Param:
    return Param(
        "order",
        "Order of the reaction.",
        unit="1",
        symbol="n",
        hard_min=0.0,
        hard_max=maximum,
        required=False,
        default=1.0,
        default_reason="first order",
    )


def _bessel_ratio(x: float) -> tuple[float, float]:
    """I1(x)/I0(x) and 1/I0(x)."""
    if x > 30.0:
        # Large argument: asymptotic series, scaled by exp(x)/√(2πx).
        def series(mu: float) -> float:
            total, term = 1.0, 1.0
            for k in range(1, 12):
                term *= -(mu - (2 * k - 1) ** 2) / (k * 8.0 * x)
                total += term
            return total

        zero = series(0.0)
        return series(4.0) / zero, math.exp(-x) * math.sqrt(2.0 * math.pi * x) / zero
    term0, term1 = 1.0, x / 2.0
    zero, one = term0, term1
    for k in range(1, 200):
        term0 *= (x / 2.0) ** 2 / (k * k)
        term1 *= (x / 2.0) ** 2 / (k * (k + 1))
        zero, one = zero + term0, one + term1
        if term0 < 1e-17 * zero:
            break
    return one / zero, 1.0 / zero


def _first_order(a: int, phi: float) -> tuple[float, float]:
    if a == 1:
        ratio, centre = _bessel_ratio(phi)
        return 2.0 * ratio / phi, centre
    decay = math.exp(-phi)
    if a == 0:
        return math.tanh(phi) / phi, 2.0 * decay / (1.0 + decay * decay)
    if phi < 0.05:
        return 1.0 - phi**2 / 15.0 + 2.0 * phi**4 / 315.0, 1.0 - phi**2 / 6.0 + 7.0 * phi**4 / 360.0
    return 3.0 / phi**2 * (phi / math.tanh(phi) - 1.0), 2.0 * phi * decay / (1.0 - decay * decay)


def _zero_order(a: int, phi: float) -> tuple[float, float]:
    """The reaction stops where the reactant is used up; y is the share of the radius of this core."""
    if phi**2 <= 2.0 * (a + 1):
        return 1.0, 1.0 - phi**2 / (2.0 * (a + 1))
    low, high = 0.0, 1.0
    for _ in range(100):
        y = (low + high) / 2.0
        if a == 0:
            left = (1.0 - y) ** 2 / 2.0
        elif a == 1:
            left = (1.0 - y * y) / 4.0 + (y * y * math.log(y) / 2.0 if y > 0.0 else 0.0)
        else:
            left = (1.0 - 3.0 * y * y + 2.0 * y**3) / 6.0
        if left > 1.0 / phi**2:
            low = y
        else:
            high = y
    return 1.0 - low ** (a + 1), 0.0


def _higher_order(a: int, n: float, phi: float) -> tuple[float, float | None]:
    if phi > FAR:
        slope = phi * math.sqrt(2.0 / (n + 1.0)) - 2.0 * a / (n + 3.0)
        return (a + 1) * slope / phi**2, None

    # u'' + (a/s)·u' = u^n from u = 1, u' = 0 at the centre; every end point s is the solution for one modulus.
    def slopes(s: float, u: float, w: float) -> tuple[float, float]:
        return w, u**n - (a * w / s if s > 0.0 else a * u**n / (a + 1.0))

    def step(s: float, u: float, w: float, h: float) -> tuple[float, float, float]:
        k1, m1 = slopes(s, u, w)
        k2, m2 = slopes(s + h / 2, u + h * k1 / 2, w + h * m1 / 2)
        k3, m3 = slopes(s + h / 2, u + h * k2 / 2, w + h * m2 / 2)
        k4, m4 = slopes(s + h, u + h * k3, w + h * m3)
        return s + h, u + h * (k1 + 2 * k2 + 2 * k3 + k4) / 6, w + h * (m1 + 2 * m2 + 2 * m3 + m4) / 6

    def modulus(s: float, u: float) -> float:
        return s * u ** ((n - 1.0) / 2.0)

    s, u, w = 0.0, 1.0, 0.0
    while True:
        h = 0.02 / u ** ((n - 1.0) / 2.0)
        following = step(s, u, w, h)
        if modulus(following[0], following[1]) >= phi:
            break
        s, u, w = following
    low, high = 0.0, h
    for _ in range(60):
        middle = (low + high) / 2.0
        end = step(s, u, w, middle)
        if modulus(end[0], end[1]) < phi:
            low = middle
        else:
            high = middle
    s, u, w = step(s, u, w, high)
    return (a + 1) * (w * s / u) / phi**2, 1.0 / u


def effectiveness(shape: str, n: float, phi: float) -> tuple[float, float | None]:
    """Effectiveness factor and share of the surface concentration that is left at the centre."""
    a = CURVATURE[shape]
    if phi < 1e-6:
        return 1.0, 1.0
    if n == 1.0:
        return _first_order(a, phi)
    if n == 0.0:
        return _zero_order(a, phi)
    return _higher_order(a, n, phi)


def bed_surface(diameter: float, void: float) -> float:
    """Outer surface of the particles per volume of bed."""
    return 6.0 * (1.0 - void) / diameter
