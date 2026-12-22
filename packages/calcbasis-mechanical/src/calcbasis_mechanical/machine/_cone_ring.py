"""Cone ring of the disc spring calculations (M-5404, M-5405 and M-5408): moment and hoop stress of a ring whose section turns."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._drive import positive

ROTATION = Source(
    title="Cone ring whose section turns without changing its shape",
    license_status="own_derivation",
    note="The section turns about the circle r_c = (r_e − r_i)/ln(r_e/r_i), where the hoop forces are in balance. The hoop strain at the radius r and the "
    "height z over the middle is φ·[(r − r_c)·(β − φ/2) + z]/r. Its energy, differentiated by the angle, gives the moment of the forces at the edges.",
)
POISSON = Param(
    "poisson_ratio",
    "Poisson's ratio of the disc.",
    symbol="ν",
    default=0.3,
    default_reason="steel",
    hard_min=0.0,
    hard_max=0.5,
)
SIZES = (
    positive("outer_diameter", "Outer diameter of the disc.", "mm", "D_e"),
    positive("inner_diameter", "Inner diameter of the disc.", "mm", "D_i"),
)


class ConeRing:
    """Ring with the radii r_e and r_i, the thickness t and the cone angle beta."""

    def __init__(self, calc_id: str, v, thickness: float, beta: float):
        self.outer, self.inner = v["outer_diameter"] / 2.0, v["inner_diameter"] / 2.0
        if self.inner >= self.outer:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the inner diameter is not smaller than the outer diameter.",
                hint="Give outer_diameter and inner_diameter of the single disc.",
            )
        self.wide = self.outer - self.inner
        self.log = math.log(self.outer / self.inner)
        self.centre = self.wide / self.log
        self.t, self.beta = thickness, beta
        self.stiff = v["elastic_modulus"] / (1.0 - v["poisson_ratio"] ** 2)
        self.dish = self.wide * ((self.outer + self.inner) / 2.0 - self.centre)  # ∫(r − r_c)²/r dr

    def moment(self, phi: float) -> float:
        """Force times lever that turns the section by phi, for the whole ring."""
        bend = 2.0 * self.t * self.dish * (self.beta - phi / 2.0) * (self.beta - phi)
        return math.pi * self.stiff * phi * (bend + self.t**3 * self.log / 6.0)

    def rate(self, phi: float) -> float:
        """Derivative of the moment by the angle."""
        bend = 2.0 * self.t * self.dish * (self.beta**2 - 3.0 * self.beta * phi + 1.5 * phi**2)
        return math.pi * self.stiff * (bend + self.t**3 * self.log / 6.0)

    def summit(self) -> float | None:
        """Angle at which the moment has its first maximum, if it has one before the ring is flat."""
        tilt = self.beta**2 - self.t**2 * self.log / (6.0 * self.dish)
        if tilt <= 0.0:
            return None
        return self.beta - math.sqrt(tilt / 3.0)

    def hoop(self, phi: float, r: float, side: float) -> float:
        """Hoop stress at the radius r; side +1 is the upper face, the one with the raised inner edge. Tension is positive."""
        return -self.stiff * phi * ((self.centre - r) * (self.beta - phi / 2.0) + side * self.t / 2.0) / r


def flat_check(calc_id: str, phi: float, beta: float, what: str) -> None:
    if phi > beta * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: {what} is flat before this deflection.",
            hint="Use a smaller deflection or more discs in series.",
        )
