"""Elastic critical stresses of cylinders to annex A of EN 1999-1-5, for shells that are checked as an equivalent
cylinder. The same expressions are used in A-9201, A-9202 and A-9203."""

from __future__ import annotations

from math import sqrt

from ._en1999 import YOUNG
from .a9201_shell_axial_buckling import LONG
from .a9202_shell_external_pressure import ENDS

PLAIN = (1.0, 0.0, 1.0, 0.0)  # C_theta = 1.0 for stepped walls, A.2.3.1(7)


def length_parameter(radius, thickness, length):
    return length / sqrt(radius * thickness)


def axial_critical(radius, thickness, length, ends):
    """A.1.2.1."""
    slim, omega = radius / thickness, length_parameter(radius, thickness, length)
    if omega <= 1.7:
        factor = 1.36 - 1.83 / omega + 2.07 / omega**2
    elif omega < 0.5 * slim:
        factor = 1.0
    else:
        factor = max(0.6, 1.0 - 0.2 / LONG[ends] * (2.0 * omega / slim - 1.0))
    return 0.605 * YOUNG * factor / slim


def long_hoop_critical(slim, omega, middle):
    return YOUNG / slim**2 * (0.275 + 2.03 * (middle * slim / omega) ** 4)


def hoop_critical(radius, thickness, length, coefficients):
    """A.1.3.1; coefficients from ENDS or PLAIN."""
    slim, omega = radius / thickness, length_parameter(radius, thickness, length)
    middle, first, power, second = coefficients
    if omega / middle >= 1.63 * slim:
        return long_hoop_critical(slim, omega, middle)
    factor = middle + first / omega**power - second / omega**3 if omega / middle <= 20.0 else middle
    return 0.92 * YOUNG * factor / omega / slim


def shear_critical(radius, thickness, length):
    """A.1.4.1."""
    slim, omega = radius / thickness, length_parameter(radius, thickness, length)
    if omega <= 10.0:
        factor = sqrt(1.0 + 42.0 / omega**3)
    elif omega < 8.7 * slim:
        factor = 1.0
    else:
        factor = sqrt(omega / slim) / 3.0
    return 0.75 * YOUNG * factor * sqrt(1.0 / omega) / slim


__all__ = [
    "ENDS",
    "PLAIN",
    "axial_critical",
    "hoop_critical",
    "length_parameter",
    "long_hoop_critical",
    "shear_critical",
]
