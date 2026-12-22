"""Shared sources and inputs of the coupling and universal joint calculations (M-70xx)."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._drive import positive

COUPLING = Source(
    title="Statics of shaft couplings",
    license_status="own_derivation",
    note="Balance of the torque at the coupling with the forces on pins, bushes or clamped halves, and equations of motion of "
    "the two sides of the drive. Service factors and allowable values are inputs; take them from the catalogue of the "
    "coupling or from your design rules.",
)
UNIVERSAL_JOINT = Source(
    title="Kinematics of the cardan (Hooke) joint",
    license_status="own_derivation",
    note="The two arms of the cross stay at a right angle: tan φ_2 = tan φ/cos β. Speed and acceleration are derivatives of "
    "this relation, torques follow from equal power. Two joints in series are composed as linear maps of the direction of "
    "the arms; the ratio of the two singular values gives the exact speed variation. Checked by numerical differentiation.",
)

TORQUE = positive("torque", "Torque that the coupling transmits, with the service factor.", "N*m", "T")
SHAFT = positive("shaft_diameter", "Diameter of the shaft.", "mm", "d")


def angle(name: str, text: str, symbol: str, required: bool = True, **more) -> Param:
    return Param(name, text, unit="deg", symbol=symbol, required=required, hard_min=0.0, hard_max=80.0, **more)


def inertia(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return positive(name, text, "kg*m**2", symbol, required=required)


def omega(speed: float) -> float:
    return speed * math.pi / 30.0


def largest_acceleration(cosine: float) -> tuple[float, float]:
    """Largest angular acceleration behind one joint over ω², and the angle φ in degrees at which it occurs."""
    square = 1.0 - cosine**2
    if square <= 0.0:
        return 0.0, 45.0
    q = (2.0 - square) / (2.0 * square)
    y = 2.0 / (q + math.sqrt(q * q + 2.0))  # cos 2φ
    phi = 0.5 * math.acos(min(1.0, y))
    return cosine * square * math.sin(2.0 * phi) / (1.0 - square * math.cos(phi) ** 2) ** 2, math.degrees(phi)
