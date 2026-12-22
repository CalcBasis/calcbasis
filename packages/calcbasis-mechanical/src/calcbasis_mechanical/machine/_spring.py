"""Shared sources, inputs and geometry of the spring calculations (M-50xx to M-53xx)."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Param, Source

from ._drive import positive

IS_7906_1 = Source(
    title="IS 7906 (Part 1):1997, Helical compression springs — Design and calculations for springs made from circular "
    "section wire and bar",
    publisher="Bureau of Indian Standards, 1997",
    license_status="cite_only",
    section="6.3, 7.1 and 8.1 to 8.15",
    url="https://law.resource.org/pub/in/bis/S13/is.7906.1.1997.pdf",
    note="Based on DIN 2089 Part 1:1984, the forerunner of EN 13906-1. EN 13906-1 itself was not read; compare with it "
    "where the spring has to follow the current edition. The strength diagrams are not reproduced.",
)
IS_7907_1 = Source(
    title="IS 7907 (Part 1):2004, Helical extension springs — Design and calculation for springs made from circular section "
    "wire and bar",
    publisher="Bureau of Indian Standards, 2004",
    license_status="cite_only",
    section="5 to 8 and annex A",
    url="https://law.resource.org/pub/in/bis/S13/is.7907.1.2004.pdf",
    note="Based on DIN 2089 Part 2:1992, the forerunner of EN 13906-2. The diagrams of allowable stresses are not "
    "reproduced.",
)
CURVED_BEAM = Source(
    title="Bending of a curved round wire (Winkler)",
    license_status="own_derivation",
    note="Plane sections stay plane in a bar with the radius r of its centre line. The neutral axis moves inwards to "
    "r_n = (r + √(r² − d²/4))/2, and the stress at the inner edge is q times 32·M/(π·d³).",
)


def wire(text: str = "Diameter of the wire.", **more) -> Param:
    return positive("wire_diameter", text, "mm", "d", **more)


def coil(text: str = "Mean diameter of the coils, from wire centre to wire centre.", **more) -> Param:
    return positive("coil_diameter", text, "mm", "D", **more)


def active(text: str = "Number of active coils, those that can move.", **more) -> Param:
    return positive("active_coils", text, None, "n", **more)


SHEAR_MODULUS = Param(
    "shear_modulus",
    "Shear modulus of the wire. IS 7906 (Part 1) gives 81500 MPa for cold drawn wire, 79500 MPa for oil hardened wire and "
    "78500 MPa for hot rolled bars.",
    unit="MPa",
    symbol="G",
    default=81500.0,
    default_reason="cold drawn spring steel wire",
    hard_min=0.0,
    hard_min_exclusive=True,
)
ELASTIC = Param(
    "elastic_modulus",
    "Modulus of elasticity of the wire.",
    unit="MPa",
    symbol="E",
    default=206000.0,
    default_reason="cold drawn spring steel wire",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def index(calc_id: str, ctx, wire_diameter: float, coil_diameter: float, most: float = 20.0) -> float:
    """Spring index D/d, refused where the coil cannot exist and flagged outside 4 to ``most``."""
    w = coil_diameter / wire_diameter
    if w <= 1.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: a coil of {coil_diameter:g} mm cannot be wound from {wire_diameter:g} mm wire.",
            hint="The mean coil diameter has to be larger than the wire diameter; springs mostly have 4 to 20 times.",
        )
    if not 4.0 * (1.0 - 1e-9) <= w <= most * (1.0 + 1e-9):
        ctx.warn(
            "spring_index",
            f"The spring index D/d is {w:.3g}. The standards cover 4 to {most:g}; outside that springs are hard to wind "
            "or tangle and bend sideways.",
        )
    return w


def wahl(w: float) -> float:
    """Stress correction of the inner edge of the coil, IS 7906-1 equation (1)."""
    return (4.0 * w - 1.0) / (4.0 * w - 4.0) + 0.615 / w


def rate(shear_modulus: float, d: float, big_d: float, n: float) -> float:
    return shear_modulus * d**4 / (8.0 * big_d**3 * n)


def shear(force: float, d: float, big_d: float) -> float:
    return 8.0 * big_d * force / (math.pi * d**3)


def bending_factor(radius: float, d: float) -> float:
    """Inner-edge bending stress of a curved round wire over 32·M/(π·d³)."""
    neutral = (radius + math.sqrt(radius**2 - d**2 / 4.0)) / 2.0
    ecc = radius - neutral
    inner = radius - d / 2.0
    return (neutral - inner) * d / (8.0 * ecc * inner)


SAINT_VENANT = Source(
    title="Torsion of a rectangular bar (Saint-Venant series)",
    license_status="own_derivation",
    note="With the long side a and the short side c: J = a·c³/3·[1 − 192·c/(π⁵·a)·Σ tanh(j·π·a/(2·c))/j⁵] and the largest "
    "stress, in the middle of the long side, G·θ·c·[1 − 8/π²·Σ 1/(j²·cosh(j·π·a/(2·c)))], both over j = 1, 3, 5, …",
)


def rectangle(side: float, other: float) -> tuple[float, float]:
    """Torsion constant J and torsion section modulus of a rectangular section."""
    a, c = max(side, other), min(side, other)
    twist = peak = 0.0
    for j in range(1, 60, 2):
        x = j * math.pi * a / (2.0 * c)
        twist += math.tanh(x) / j**5
        peak += 0.0 if x > 300.0 else 1.0 / (j**2 * math.cosh(x))
    constant = a * c**3 / 3.0 * (1.0 - 192.0 * c / (math.pi**5 * a) * twist)
    return constant, constant / (c * (1.0 - 8.0 / math.pi**2 * peak))


GOODMAN = Source(
    title="Goodman line of a spring wire",
    license_status="own_derivation",
    note="The line runs through the endurance point of the test and through the ultimate strength on the mean axis. In service the low "
    "load of a spring is its preload and stays; only the high load grows. The safety that counts keeps the lowest stress and stretches the "
    "stroke.",
)


class Fatigue(NamedTuple):
    swing: float
    mean: float
    stroke_safety: float
    load_safety: float
    allowable: float  # amplitude that the wire endures at this mean stress


def goodman(calc_id: str, first: float, last: float, strength: float, test_mean: float, test_swing: float) -> Fatigue:
    """Safety of a wire that swings between two stresses; the test point is (test_mean, test_swing)."""
    if test_mean >= strength:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the mean stress of an endurance test is not below the ultimate strength.",
            hint="Check the mean stress of the test and the strength; both have to be shear stresses or both bending stresses.",
        )
    if first >= strength:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the lowest load alone brings the wire to {first:.4g} MPa, its ultimate strength is {strength:g} MPa.",
            hint="The wire would break at once. Use a thicker wire or a lower load.",
        )
    swing, mean = (last - first) / 2.0, (last + first) / 2.0
    reversed_ = test_swing / (1.0 - test_mean / strength)
    slope = 1.0 / reversed_ + 1.0 / strength
    return Fatigue(
        swing,
        mean,
        (1.0 - first / strength) / (swing * slope),
        1.0 / (swing / reversed_ + mean / strength),
        reversed_ * (1.0 - mean / strength),
    )


def test_mean(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, default=0.0, default_reason="fully reversed test", hard_min=0.0)
